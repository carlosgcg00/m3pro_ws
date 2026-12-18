#!/usr/bin/env python3
"""Export single-page Draw.io files to PNG with embedded diagram data."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree


def collect_diagrams(inputs):
    diagrams = []
    for path in inputs:
        if path.is_dir():
            diagrams.extend(sorted(path.glob("*.drawio")))
        elif path.suffix == ".drawio" and path.is_file():
            diagrams.append(path)
        else:
            raise ValueError(f"Expected a .drawio file or directory: {path}")
    if not diagrams:
        raise ValueError("No .drawio files found in the supplied paths.")
    return list(dict.fromkeys(path.resolve() for path in diagrams))


def check_single_page(diagram):
    root = ElementTree.parse(diagram).getroot()
    if root.tag == "mxGraphModel":
        return
    if root.tag != "mxfile" or len(root.findall("diagram")) != 1:
        raise ValueError(f"Expected a single-page Draw.io file: {diagram}")


def export_png(drawio, diagram, wslpath):
    preview = diagram.with_suffix(".png")
    with tempfile.TemporaryDirectory(prefix=".drawio-export-", dir=diagram.parent) as temp:
        output = Path(temp) / preview.name
        paths = [str(output), str(diagram)]
        if wslpath:
            paths = [
                subprocess.check_output([wslpath, "-w", path], text=True).strip()
                for path in paths
            ]
        subprocess.run(
            [drawio, "-x", "-f", "png", "-e", "-b", "10", "-o", *paths],
            check=True,
        )
        with output.open("rb") as image:
            if image.read(8) != b"\x89PNG\r\n\x1a\n":
                raise ValueError(f"Draw.io produced an invalid PNG for {diagram}")
        output.replace(preview)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path, help="Draw.io files or directories")
    parser.add_argument("--drawio", default=os.environ.get("DRAWIO_BIN", "drawio"))
    args = parser.parse_args()

    try:
        diagrams = collect_diagrams(args.inputs)
        for diagram in diagrams:
            check_single_page(diagram)
        drawio = shutil.which(args.drawio)
        if drawio is None:
            raise ValueError("Draw.io Desktop was not found. Set DRAWIO_BIN or use --drawio.")
        wslpath = shutil.which("wslpath") if drawio.lower().endswith(".exe") else None
        for diagram in diagrams:
            export_png(drawio, diagram, wslpath)
    except (OSError, ValueError, ElementTree.ParseError, subprocess.CalledProcessError) as error:
        print(f"Export failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
