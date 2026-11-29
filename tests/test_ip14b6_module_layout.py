from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLASS = (ROOT / "src/ksound_hub/glass_app.py").read_text(encoding="utf-8")


def test_ip14b6_build_marker_and_responsive_module_cards():
    assert 'APP_BUILD = "IP' in GLASS
    modules = GLASS.split("def _modules_page(self) -> QWidget:", 1)[1].split("def _settings_page(self) -> QWidget:", 1)[0]
    assert "card_layout = QVBoxLayout(card)" in modules
    assert "top_row = QHBoxLayout()" in modules
    assert "actions_row = QHBoxLayout()" in modules
    assert "state_label.setWordWrap(True)" in modules
    assert "self.module_cards[module_id] = card" in modules
    # IP17y uses independent scroll pages for Modules and Settings.
    assert "return self._make_scroll_page(content)" in modules
    scroll_helper = GLASS.split("def _make_scroll_page(", 1)[1].split("def _notify_visual", 1)[0]
    assert "AdaptiveScrollArea()" in scroll_helper
    assert "scroll.setWidget(content)" in scroll_helper
    settings = GLASS.split("def _settings_page(self) -> QWidget:", 1)[1].split("def _module_state_text", 1)[0]
    assert "scroll.set_content_width_locked(True)" in settings
    assert "card_layout = QHBoxLayout(card)" not in modules


def test_module_actions_are_not_forced_into_the_header_row():
    modules = GLASS.split("def _modules_page(self) -> QWidget:", 1)[1].split("def _settings_page(self) -> QWidget:", 1)[0]
    assert "top_row.addWidget(check" in modules
    assert "actions_row.addWidget(restart)" in modules
    assert "actions_row.addWidget(uninstall)" in modules
    assert modules.index("card_layout.addLayout(top_row)") < modules.index("card_layout.addLayout(actions_row)")
