import base64
import os
from pathlib import Path
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote_to_bytes
import zlib

from export_png import png_dimensions
from validate_diagram import read_page

REPO = Path(__file__).resolve().parents[1]
DIAGRAM = REPO / "tests" / "fixtures" / "software_only" / "01-L3-ROS-communication.drawio"
EXPORT = REPO / "scripts" / "export_png.py"
PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a0uUAAAAASUVORK5CYII="


class ExportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="ros2 diagram ")
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        self.diagram = self.path / "first diagram.drawio"
        shutil.copyfile(DIAGRAM, self.diagram)
        self.command = self.path / "mock drawio"
        self.command.write_text(
            "#!/bin/sh\nexec " + shlex.quote(sys.executable) + " -c " + shlex.quote(
                "import base64, pathlib, sys\n"
                "flags, output, diagram = sys.argv[1:-2], *sys.argv[-2:]\n"
                "assert flags == ['-x', '-f', 'png', '-e', '-b', '10', '-o']\n"
                "if 'failed' in diagram: sys.exit(5)\n"
                "data = b'bad' if 'invalid' in diagram else base64.b64decode(" + repr(PNG) + ")\n"
                "pathlib.Path(output).write_bytes(data)\n"
            ) + ' "$@"\n'
        )
        self.command.chmod(0o755)

    def export(self, *inputs, explicit=True):
        flags = ["--drawio", str(self.command)] if explicit else []
        env = {**os.environ, "DRAWIO_BIN": str(self.command)}
        return subprocess.run([sys.executable, str(EXPORT), *flags, *inputs], env=env, capture_output=True, text=True)

    def test_export_space_paths_and_deduplicate(self):
        result = self.export(self.path, self.diagram, explicit=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.count("Exported "), 1)
        self.assertEqual(png_dimensions(self.diagram.with_suffix(".png")), (1, 1))

    def test_failure_does_not_replace_old_png_or_block_other_views(self):
        failed = self.path / "00 failed.drawio"
        shutil.copyfile(DIAGRAM, failed)
        previous = failed.with_suffix(".png")
        previous.write_bytes(b"old")
        result = self.export(self.path)
        self.assertEqual(result.returncode, 1)
        self.assertIn(failed.name, result.stderr)
        self.assertEqual(previous.read_bytes(), b"old")
        self.assertTrue(self.diagram.with_suffix(".png").exists())

    def test_invalid_preview_is_not_installed(self):
        name = self.path / "invalid diagram.drawio"
        shutil.copyfile(DIAGRAM, name)
        previous = name.with_suffix(".png")
        original = base64.b64decode(PNG)
        previous.write_bytes(original)
        self.assertEqual(self.export(name).returncode, 1)
        self.assertEqual(previous.read_bytes(), original)
        self.assertEqual(list(self.path.glob(".drawio-export-*")), [])

    @unittest.skipUnless(os.environ.get("DRAWIO_INTEGRATION"), "set DRAWIO_INTEGRATION to a local Draw.io Desktop executable")
    def test_desktop_integration(self):
        result = subprocess.run(
            [sys.executable, str(EXPORT), "--drawio", os.environ["DRAWIO_INTEGRATION"], self.diagram],
            capture_output=True, text=True, timeout=90,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        preview = self.diagram.with_suffix(".png")
        self.assertGreater(png_dimensions(preview)[0], 1)

        # Verify the embedded source with the text chunks emitted by Draw.io.
        data = preview.read_bytes()
        offset = 8
        extracted = self.path / "embedded.drawio"
        while offset + 12 <= len(data):
            size, kind = struct.unpack_from(">I4s", data, offset)
            chunk = data[offset + 8:offset + 8 + size]
            offset += size + 12
            key, _, content = chunk.partition(b"\0")
            if key == b"mxGraphModel" and kind in {b"tEXt", b"zTXt"}:
                if kind == b"zTXt":
                    content = zlib.decompress(content[1:])
                extracted.write_bytes(unquote_to_bytes(content))
                break
        self.assertTrue(extracted.is_file(), "PNG lacks Draw.io diagram source")
        root = read_page(extracted)
        self.assertIsNotNone(root.find(".//object[@id='acquisition']/mxCell"))
        self.assertIsNotNone(root.find(".//object[@id='e0']/mxCell[@edge='1']"))
