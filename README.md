# Session Compass demo

Records the demo that the [Session Compass](https://github.com/tonywu71/session-compass) README and docs site show.

![The Session Compass demo: the band above the prompt, then the side pane that /compass opens](https://raw.githubusercontent.com/tonywu71/session-compass/main/docs/assets/demo.gif)

`demo.html` plays a short scripted session. It draws every frame with the mod's own renderer, `docs/assets/views.js` and `docs/assets/compass.css` from the session-compass repository, so the demo always matches what the mod draws. `record.py` steps through the page frame by frame with Playwright and encodes the frames with ffmpeg.

## Setup

Clone both repositories side by side:

```text
code/
├── session-compass/
└── session-compass-demo/
```

Install [uv](https://docs.astral.sh/uv/) and ffmpeg (`brew install ffmpeg` on macOS). The first run also needs a browser, installed with the Playwright version that `record.py` pins:

```bash
uv run --with playwright==1.55.0 playwright install chromium
```

## Usage

To preview, open `demo.html` in a browser. It loops.

To record, run from this folder:

```bash
uv run record.py
```

It writes `../session-compass/docs/assets/demo.gif` and `demo.mp4`.

## Versions

Each commit here matches one release of Session Compass. Its tag here is `v<version>`, such as `v0.2.0`, and the same release is tagged `session-compass--v<version>` in the session-compass repository. To record the demo of a given release, check out both tags.

## License

[MIT](LICENSE)
