#!/usr/bin/env python3
"""Entry for make.fun news-image-20261207: sum up 7 December 2026's world
news in one image.

Pure stdlib. Copies the pre-rendered entry.png (drawn by render.py in
this repository) to the output path the bounty names:
argv[1], or $MAKEFUN_OUTPUT_DIR, or /output. Deterministic: the same
bytes every run.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out = None
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        out = os.environ["MAKEFUN_OUTPUT_DIR"]
    else:
        out = "/output"
    if os.path.isdir(out):
        out = os.path.join(out, "entry.png")
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "entry.png"), out)


if __name__ == "__main__":
    main()
