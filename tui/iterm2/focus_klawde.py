#!/usr/bin/env python3
"""One-shot script to focus the klawde TUI window from any iTerm2 session.

Setup (iTerm2-native; binding is iTerm2-scoped, fires only while iTerm2
is the focused app):

  1. Enable iTerm2's Python API: Settings -> General -> Magic ->
     "Enable Python API". First Python script run also prompts to
     install iTerm2's bundled Python runtime.

  2. Copy this file into iTerm2's Scripts folder so it appears in the
     Scripts menu (do NOT use AutoLaunch/ -- this is one-shot, not a
     daemon):

       cp tui/iterm2/focus_klawde.py \\
         "$HOME/Library/Application Support/iTerm2/Scripts/"

  3. Bind a hotkey: Settings -> Keys -> Key Bindings -> + ->
       Keyboard Shortcut: your combo (e.g. Ctrl+K)
       Action: "Select Menu Item..." -> Scripts -> focus_klawde.py
     ("Reveal focus_klawde.py" only opens Finder; pick the run entry.)

For a true system-wide hotkey (works while another app is focused), use
Shortcuts.app, Karabiner-Elements, Hammerspoon, Raycast, or similar
instead -- they can shell out to this script directly.

Reads klawde's iTerm2 session ID from
${XDG_RUNTIME_DIR:-/tmp}/klawde-iterm2.window and activates that session.
"""
from __future__ import annotations

import os
from pathlib import Path

import iterm2


async def main(connection: iterm2.Connection) -> None:
    state_file = Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp")) / "klawde-iterm2.window"
    if not state_file.exists():
        return
    session_id = state_file.read_text().strip()
    if not session_id:
        return

    app = await iterm2.async_get_app(connection)

    # Direct lookup first (fast path).
    session = app.get_session_by_id(session_id)

    # The w0t0p0: prefix encodes window/tab/pane position and can change
    # when layout changes. Fall back to matching on the UUID part only.
    if session is None:
        target = session_id.split(":")[-1] if ":" in session_id else session_id
        for window in app.windows:
            for tab in window.tabs:
                for s in tab.sessions:
                    sid = s.session_id
                    candidate = sid.split(":")[-1] if ":" in sid else sid
                    if candidate == target:
                        session = s
                        break
                if session is not None:
                    break
            if session is not None:
                break

    if session is not None:
        await session.async_activate()


iterm2.run_until_complete(main)
