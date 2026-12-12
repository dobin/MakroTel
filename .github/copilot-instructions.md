# MakroTel – Copilot Instructions

MakroTel is a Python UI/BBS framework for French Minitel terminals (1200 baud) that also runs in a local curses terminal for development. It uses a page & component system with a diffing framebuffer so only changed cells are sent over the slow line (enabling controlled animations).

## Run / test

- Install: `pip install -r requirements.txt` (feedparser, pyserial; curses mode also needs `curses`, on Windows `windows-curses`).
- Curses (dev) mode: `python makrotel.py`
- Real Minitel / stdin mode: `python minitel.py` (logs go to stdout here; in curses mode they go to `makrotel.log`).
- No build or lint tooling is configured.
- Tests (`tests/test_*.py`) are plain functions that are also runnable as scripts, e.g. `python tests\test_page_stack.py`. Run from the repo root.
- **Gotcha:** the root-level `pytest.py` is a PyMinitel experiment script, not pytest; it shadows the real `pytest` from the repo root. Prefer running test files directly.
- `tests/test_rss*.py` hit the network.

## Architecture

- **Entry points** `makrotel.py` (curses) and `minitel.py` (serial/stdin) each call `config_set_mode("curses"|"minitel")` *before* importing the rest, build `FrameBuffer` → `Terminal` → `Engine`, instantiate every `Page`, register them with `engine.pageManager.add_page(...)`, set the rotation list, and loop `engine.Tick()` every `REFRESH_TIME`. **A new page must be registered in both entry points.** Global settings and `PROG_MODE` live in `config.py` (imported with `from config import *`).
- **Engine** (`engine.py`): `Tick()` reads a key from the terminal and forwards it to the current page, handles timed page rotation (`PAGE_ROTATION_INTERVAL`, reset on any key), and calls `page.Tick()`. A daemon thread `draw_loop` waits on `framebuffer.draw_event`, then calls `terminal.draw_buffer()`. On page change it calls `page.Initial()` and switches video mode (40/80 columns) if `page.mode` differs.
- **FrameBuffer** (`framebuffer.py`): grid of cells (char + `CharacterAttributes`: color, size, underline, blink, inverted, plus `z`/`order` for layering). Components write into it; setting `draw_event` triggers a redraw of the differences.
- **Terminals** (`terminals/`): abstract `Terminal` with `terminal_curses.py` and `terminal_minitel.py`; `video*.py`, `minitel_model.py`, `minitel_constants.py` hold video-mode details and `MinitelVideoMode`.
- **Pages** (`pages/`): `Page` subclasses hold a `components` list and override `Initial/Tick/KeyPressed`. `PageManager` (in `pages/page.py`) keeps pages by name, a navigation stack (`set_current_page` pushes, `go_back` pops), an optional `pageInput` dict passed between pages (read once via `get_page_input_once()`), and a rotation list. Auto-rotation intentionally bypasses the stack.
- **Components** (`components/`): `Component(framebuffer, x, y, h, w)` base with `Initial/Tick/KeyPressed`; widgets (menu, textfield, tabs, container, pageable textarea, …) build on it. Input keys are `Sequence` objects; key constants, `MINITEL_COLOR`, `MINITEL_SIZE` and line-drawing chars are in `constants/keys.py`.
- **Data** (`data/`): ASCII art, Meditations quotes (`parse_meditations.py` generates `quotes/`), ezine content. `docs/` has implementation notes for ComponentTabs and the ezines pages. `experiments/` are throwaway scripts.

## Conventions

- Screen is 40 or 80 columns wide, `HEIGHT = 25` rows; row 0 is the status bar (e.g. `ComponentClock` at 0,0). Positions are `(x, y)` = column, row.
- Page/component/engine lifecycle methods are PascalCase (`Tick`, `Initial`, `KeyPressed`); other helpers are snake_case.
- Use `myLogger.log(...)`, never `print` (it would corrupt the curses/Minitel display); guard noisy logs with `if DEBUG:`.
- Pages are constructed as `PageX(framebuffer, "Name")` and the name is the key for navigation (`pageManager.set_current_page("Name", pageInput)`) and rotation.
- Some ASCII characters (`` ` { \ ¦ } ^ ~ / _ ``) are non-standard on Minitel Videotex; handle text containing them carefully.
