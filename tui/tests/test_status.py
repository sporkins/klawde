from __future__ import annotations

from klawde.tui import _fmt_term_id, _status_icon


def test_running_is_green_dot() -> None:
    t = _status_icon("running")
    assert t.plain == "●"
    assert "green" in str(t.style)


def test_needs_approval_is_yellow_pause() -> None:
    t = _status_icon("needs_approval")
    assert t.plain == "⏸"
    assert "yellow" in str(t.style)


def test_unknown_defaults_to_running() -> None:
    t = _status_icon("")
    assert t.plain == "●"
    assert "green" in str(t.style)



def test_fmt_term_id_kitty_window_id() -> None:
    assert _fmt_term_id(7, None) == "   7"


def test_fmt_term_id_iterm2_session_id() -> None:
    # "w0t0p0:ABCD1234-..." -> strip prefix, show first 8 chars of UUID part
    result = _fmt_term_id(None, "w0t0p0:ABCD1234-XXXX-XXXX-XXXX-XXXXXXXXXXXX")
    assert result == "ABCD1234"


def test_fmt_term_id_iterm2_no_colon() -> None:
    # Fallback when there's no colon separator
    result = _fmt_term_id(None, "ABCD1234EFGH5678")
    assert result == "ABCD1234"


def test_fmt_term_id_neither() -> None:
    assert _fmt_term_id(None, None) == "—"


def test_fmt_term_id_kitty_takes_precedence() -> None:
    # Both present — kitty wins (shouldn't happen in practice but must be stable)
    assert _fmt_term_id(42, "w0t0p0:ABCD1234-XXXX") == "  42"
