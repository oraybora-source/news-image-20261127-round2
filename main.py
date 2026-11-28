# THE WORLD IN ONE DAY — news-image-20261127 entry.
# Python 3.13, standard library only. Copies the entry image beside this
# file to /output/entry.png (MAKEFUN_OUTPUT_DIR stands in for /output
# outside the grader's container):
#   mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
#
# The image is drawn from code by build-final-ni27.py (deterministic;
# re-running it reproduces the same bytes): 1024x1024 PNG, 156731 bytes,
# sha256 2a138ced575326ee331120b296c070b0cfc76a330bc8f2d6a719da21b6c99781.
# This program only copies it — it does not redraw or alter it.

import os
import shutil
from pathlib import Path


def main() -> None:
    here = Path(__file__).resolve().parent
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(here / "entry.png", out / "entry.png")


if __name__ == "__main__":
    main()
