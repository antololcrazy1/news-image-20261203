"""Publish the approved entry image for make.fun news-image-20261203.

Copies the bundled entry.png next to this file to /output/entry.png.
"""

from pathlib import Path
import shutil


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    output_dir = Path("/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output_dir / "entry.png")


if __name__ == "__main__":
    main()
