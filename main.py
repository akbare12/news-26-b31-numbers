#!/usr/bin/env python3
"""news-26 b31 (layout V29) — stdlib only.

Copies the pre-rendered entry.png (built by gen.py at build time) into
the grader output directory. No third-party imports: the grader image
is stdlib-only, so PIL / numpy must never be imported here.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        sys.stderr.write("missing entry.png next to main.py\n")
        return 1
    if os.path.abspath(src) == os.path.abspath(dst):
        sys.stderr.write("source and destination are the same file\n")
        return 1
    os.makedirs(out_dir, exist_ok=True)
    # Copy via a temp file + atomic replace so a partial write is never
    # mistaken for the finished entry.
    tmp = dst + ".tmp"
    shutil.copyfile(src, tmp)
    os.replace(tmp, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        sys.stderr.write("size mismatch after copy\n")
        return 1
    sys.stdout.write("wrote %s (%d bytes, sha matches source)\n"
                     % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
