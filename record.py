# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.55.0"]
# ///
"""Record demo.html to the mod's docs/assets/demo.gif and demo.mp4, one screenshot per frame.

The page draws with the mod's own renderer, so this repository expects the session-compass
repository next to it, at ../session-compass. Run from this repository's root:
    uv run record.py

Frames are captured at 2x, so the MP4 stays sharp on high-density screens. The GIF, which the
README uses, is scaled down to keep it small.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

FPS = 12
WIDTH = 1200
HEIGHT = 720
ROOT = Path(__file__).resolve().parent
COMPASS = ROOT.parent / "session-compass"
PAGE = ROOT / "demo.html"
GIF = COMPASS / "docs" / "assets" / "demo.gif"
MP4 = GIF.with_suffix(".mp4")


def _ffmpeg(frames_dir: Path, *args: str) -> None:
    """Run ffmpeg on the numbered frames in frames_dir, with args after the input."""
    pattern = str(frames_dir / "%04d.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", pattern, *args], check=True)


def _capture_frames(frames_dir: Path) -> int:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=2)
        page.goto(f"{PAGE.as_uri()}?record")
        page.evaluate("document.fonts.ready")
        # A failed font download still resolves fonts.ready, and the frames silently use a fallback font.
        if not page.evaluate(
            "[...document.fonts].some(f => f.family.includes('JetBrains Mono') && f.status === 'loaded')"
        ):
            sys.exit("The web fonts did not load: recording needs access to fonts.googleapis.com")
        duration: float = page.evaluate("window.DURATION")
        count = int(duration * FPS)
        for index in range(count):
            page.evaluate(f"window.renderAt({index / FPS})")
            page.locator("#stage").screenshot(path=frames_dir / f"{index:04d}.png", animations="disabled")
        browser.close()
    return count


def _encode_gif(frames_dir: Path) -> None:
    # A palette built from all frames keeps the terminal colors exact and the file small.
    palette = str(frames_dir / "palette.png")
    scale = f"scale={WIDTH}:-1:flags=lanczos"
    _ffmpeg(frames_dir, "-vf", f"{scale},palettegen=max_colors=128:stats_mode=full", palette)
    _ffmpeg(
        frames_dir, "-i", palette, "-lavfi", f"[0:v]{scale}[x];[x][1:v]paletteuse=dither=none", "-loop", "0", str(GIF)
    )


def _encode_mp4(frames_dir: Path) -> None:
    _ffmpeg(
        frames_dir,
        *("-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart"),
        str(MP4),
    )


def main() -> None:
    if shutil.which("ffmpeg") is None:
        sys.exit("ffmpeg is required: brew install ffmpeg")
    # Without the renderer the page loads blank and every frame is empty, so stop before recording.
    if not (COMPASS / "docs" / "assets" / "views.js").exists():
        sys.exit(f"The session-compass repository must be at {COMPASS}")
    with tempfile.TemporaryDirectory() as tmp:
        frames_dir = Path(tmp)
        count = _capture_frames(frames_dir)
        _encode_gif(frames_dir)
        _encode_mp4(frames_dir)
    for path in (GIF, MP4):
        print(f"Wrote {path}: {count} frames at {FPS} fps, {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
