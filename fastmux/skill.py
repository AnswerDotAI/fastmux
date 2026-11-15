# NB: this file is designed for an LLM reader, not a human. Add it to your LLM's context and ask it to explain.
r"""Work with tmux sessions, windows, and panes from Python, plus named background sessions keyed by sid. Use this when code needs to read what is on a terminal, send input to a TUI or other rich terminal app, build pane layouts, search text across terminals, or keep a terminal open that you and the user can both see. For plain line-oriented programs (REPLs, shells, ssh) use `ptymini.skill`'s bgterm sessions instead. They share this module's wait parameters (`wait_ms`, `until=`, `settle_ms`). tmux is for when the terminal itself matters.

notation: /why

- handles or sids: same objects; choose by who holds the reference
- handles (`tmux()`, `tmux(target)`): persistent process, sessions you own; richest API
- sids (`start_session(sid)`): sessions that outlive a call, are shared with user (`tmux attach -t <sid>`) or are used across contexts
- handle: dict of tmux fields (`p.cmd`, `p.dead`), valid after rename or renumbering; `refresh()`: updates in place
- `Pane` feature with no sid function (`wait`, `search`, splits, slicing): `pane(sid)`
- `sid=None`: user's current pane; only when offered

## Read

- `repr(p)`: screen; `p[3]`, `p[-200:]`, `len(p)`: transcript, scrollback + screen; `p['id']`: field
- TUI: `p.screen()`: viewport, size, cursor
- large structured output: have the program write a file    /captures are screen snapshots, not byte-perfect

## Send, wait

- after input: `wait_ms` (`p.send('ls\n', wait_ms=2000)`), not an immediate re-read    /output takes time
- waits: short (`wait_ms` a few seconds, `settle_ms` 1-3 s); timeout returns latest capture, no error: read it, then decide; spinner still going after three short polls: rethink what you're waiting for
- `until=`: regex only the awaited output produces; spinners, clocks never settle: `until`, not `settle_ms`

## Layouts, search, sharing

- splits, new windows: leave `focus=False`    /never moves an attached user's cursor
- `.kill()`: `sys.audit` event first
- search: `.search(pat)` on any handle; server-wide: `tmux().search(pat)`; `tmux(hit.target)`: pane that printed hit
- targets: only ids, `target` strings, sids from fastmux or user    /hand-built ones ambiguous: session `5` can resolve as window index
- work in sessions you created; kill them when done    /other sessions may have a user watching
"""

from fastmux.core import *
from fastmux.bg import *
from pyskills.core import allow

__all__ = ['tmux', 'new_session', 'current_pane', 'TmuxError', 'Session', 'Window', 'Pane', 'Capture', 'Screen',
           'Sessions', 'Windows', 'Panes', 'SearchMatch', 'SearchResults', 'SEARCH_LINES',
           'SESSION_PREFIX', 'start_session', 'pane', 'send', 'send_keys', 'interrupt', 'poll', 'click', 'wheel', 'display', 'screen',
           'close', 'managed_sessions']

allow(tmux, current_pane, start_session, pane, send, send_keys, interrupt, poll, click, wheel, display, screen, close, managed_sessions,
        {
            Sessions: ['search'],
            Session: ['refresh', 'windows', 'panes', 'pane', 'search'],
            Window: ['refresh', 'panes', 'search'],
            Pane: ['refresh', 'fmt', 'capture', 'text', 'ansi', 'display', 'screen', 'click', 'wheel', 'poll', 'wait', 'search'],
        })
