# Session Compass demo

Records the demo GIF and MP4 that the [Session Compass](https://github.com/tonywu71/session-compass) README and docs show.

`demo.html` draws every frame with the mod's own renderer, `docs/assets/views.js` and `docs/assets/compass.css`. So this repository expects the session-compass repository next to it:

```text
code/
├── session-compass/
└── session-compass-demo/
```

To record, install [uv](https://docs.astral.sh/uv/) and ffmpeg, then run from this folder:

```bash
uv run --with playwright==1.55.0 python record.py   # writes ../session-compass/docs/assets/demo.gif and demo.mp4
```

The first run may also need `uv run --with playwright==1.55.0 playwright install chromium`.

To preview the animation, open `demo.html` in a browser.
