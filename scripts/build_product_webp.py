"""Rasteriza las fuentes SVG de producto a WebP para el runtime.

Requiere Pillow y Microsoft Edge (o la variable de entorno EDGE_PATH).

Uso:
    python scripts/build_product_webp.py

Los SVG se leen de scripts/art_sources/ y los WebP se escriben en
app/static/img/products/. El resultado es 1200x900, sin pérdida y sin red.
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "scripts" / "art_sources"
OUTPUT_DIR = ROOT / "app" / "static" / "img" / "products"

EDGE_CANDIDATES = [
    os.getenv("EDGE_PATH", ""),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    shutil.which("msedge") or "",
]


def find_edge() -> str:
    for candidate in EDGE_CANDIDATES:
        if candidate and Path(candidate).is_file():
            return candidate
    raise SystemExit(
        "No se encontró Microsoft Edge. Define EDGE_PATH con la ruta al ejecutable."
    )


def render(edge: str, source: Path, target: Path) -> None:
    subprocess.run(
        [
            edge,
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--window-size=1200,900",
            f"--screenshot={target.as_posix()}",
            source.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def main() -> None:
    edge = find_edge()
    sources = sorted(SOURCE_DIR.glob("*.svg"))
    if not sources:
        raise SystemExit(f"No hay fuentes SVG en {SOURCE_DIR}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temporary:
        temporary_dir = Path(temporary)
        for source in sources:
            png = temporary_dir / f"{source.stem}.png"
            webp = OUTPUT_DIR / f"{source.stem}.webp"
            render(edge, source, png)
            with Image.open(png) as image:
                image.convert("RGB").save(webp, "WEBP", lossless=True, method=6)
            print(f"{webp.name}: {webp.stat().st_size} bytes")

    print(f"Generados {len(sources)} WebP en {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
