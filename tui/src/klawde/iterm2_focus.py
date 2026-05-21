from __future__ import annotations

import sys


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: python -m klawde.iterm2_focus <session_id>", file=sys.stderr)
        sys.exit(1)
    session_id = sys.argv[1]

    try:
        import iterm2
    except ImportError:
        print("iterm2 package not installed — run: pip install iterm2", file=sys.stderr)
        sys.exit(1)

    async def _focus(connection: iterm2.Connection) -> None:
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

        if session is None:
            print(f"iTerm2 session not found: {session_id}", file=sys.stderr)
            sys.exit(1)

        await session.async_activate()

    iterm2.run_until_complete(_focus)


if __name__ == "__main__":
    main()
