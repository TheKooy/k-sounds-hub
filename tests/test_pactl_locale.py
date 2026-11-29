"""Regression tests for locale-neutral audio commands, without starting audio."""
import ast
import os
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


def method(path, name, **globals_):
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    matches = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(matches) == 1
    ns = dict(os=os, re=re, subprocess=subprocess, **globals_)
    exec(compile(ast.Module(body=matches, type_ignores=[]), path, "exec"), ns)
    return ns[name]


GLASS = "src/ksound_hub/glass_app.py"


@pytest.mark.parametrize("locale", ["fr_FR.UTF-8", "de_DE.UTF-8", "en_US.UTF-8", "C.UTF-8"])
def test_device_and_route_parsing_locale(monkeypatch, locale):
    monkeypatch.setenv("LC_ALL", locale)
    monkeypatch.setenv("LANGUAGE", "fr")
    monkeypatch.setenv("PULSE_SERVER", "test-server")

    def run(args, **kwargs):
        assert kwargs["env"]["LC_ALL"] == "C"
        assert kwargs["env"]["LANGUAGE"] == "C"
        assert kwargs["env"]["PULSE_SERVER"] == "test-server"
        assert kwargs["encoding"] == "utf-8"
        output = (
            "Sink #57\n    Name: alsa_output.usb-test\n    Description: Casque stéréo 🎧\n"
            if args[-1] == "sinks" else
            "Source #59\n    Name: alsa_input.usb-test\n    Description: Micro édition\n"
            if args[-1] == "sources" else
            "Sink Input #42\n"
        )
        return subprocess.CompletedProcess(args, 0, output, "")

    monkeypatch.setattr(subprocess, "run", run)
    controller = SimpleNamespace()
    controller._pactl = lambda *args: method(GLASS, "_pactl")(controller, *args)
    blocks = method(GLASS, "_pactl_blocks")
    assert blocks(controller, "sinks") == [
        {"name": "alsa_output.usb-test", "description": "Casque stéréo 🎧"}
    ]
    assert blocks(controller, "sources") == [
        {"name": "alsa_input.usb-test", "description": "Micro édition"}
    ]
    assert method(GLASS, "_pactl_route_text")(controller, "list", "sink-inputs").startswith("Sink Input #42")
    assert os.environ["LC_ALL"] == locale


def test_device_watcher_locale():
    tree = ast.parse((ROOT / GLASS).read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_start_device_watch_process")
    calls = {
        tuple(arg.value for arg in n.args)
        for n in ast.walk(fn)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
        and n.func.attr == "insert" and len(n.args) == 2
        and all(isinstance(arg, ast.Constant) for arg in n.args)
    }
    assert ("LC_ALL", "C") in calls
    assert ("LANGUAGE", "C") in calls
