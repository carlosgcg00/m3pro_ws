import base64
import json
import re
from pathlib import Path
import tempfile
import unittest
from urllib.parse import quote
from xml.etree import ElementTree as ET
import zlib

from validate_architecture import read_json
from validate_diagram import TOKENS, read_page, validate_page

FIXTURE = Path(__file__).parent / "fixtures" / "software_only"
DIAGRAM = FIXTURE / "01-L3-ROS-communication.drawio"
ASSETS = TOKENS.parent
REPO = ASSETS.parent


class DiagramValidationTests(unittest.TestCase):
    def setUp(self):
        self.model = read_page(DIAGRAM)
        self.tokens = read_json(TOKENS)
        self.architecture = read_json(FIXTURE / "architecture.json")

    def check(self):
        return validate_page(self.model, self.tokens, self.architecture, diagram_name=DIAGRAM.name)

    def test_native_example(self):
        self.assertEqual(self.check(), ([], []))

    def test_templates(self):
        paths = sorted((ASSETS / "templates").glob("*.drawio"))
        self.assertEqual(len(paths), 19)
        for path in paths:
            with self.subTest(path=path):
                page = read_page(path)
                self.assertEqual(validate_page(page, self.tokens, allow_placeholders=True), ([], []))
                self.assertIn("unresolved template placeholder", " ".join(validate_page(page, self.tokens)[0]))

    def test_view_catalog_pairs_each_template_with_a_golden(self):
        catalog = (REPO / "references/viewpoints.md").read_text()
        entries = re.findall(
            r"\| ([A-Z]+) \| .*?\[Template\]\(\.\./assets/templates/([^)]*)\)"
            r" \| \[Example\]\(\.\./examples/([^)]*)\)", catalog
        )
        self.assertEqual(len(entries), 18)
        self.assertEqual(len({entry[0] for entry in entries}), 18)
        self.assertEqual(sorted(entry[1] for entry in entries),
                         sorted(path.name for path in (ASSETS / "templates").glob("*.drawio") if path.stem != "base"))
        self.assertEqual(sorted(entry[2] for entry in entries),
                         sorted(path.name for path in (REPO / "examples").glob("*.drawio")))
        for viewpoint, _, example in entries:
            with self.subTest(viewpoint=viewpoint):
                page = read_page(REPO / "examples" / example)
                self.assertEqual(validate_page(page, self.tokens), ([], []))

    def test_large_graph_density_warns_without_blocking_export(self):
        page = read_page(FIXTURE.parent / "large_graph" / "unrefined.drawio")
        errors, warnings = validate_page(page, self.tokens)
        self.assertEqual(errors, [])
        self.assertIn("26 architectural vertices", " ".join(warnings))
        self.assertIn("25 architectural connectors", " ".join(warnings))

    def test_library_objects(self):
        entries = json.loads(ET.parse(ASSETS / "ros2-shape-library.xml").getroot().text)
        self.assertTrue(entries)
        for entry in entries:
            with self.subTest(title=entry["title"]):
                cell = ET.fromstring(entry["xml"]).find("root/object/mxCell")
                self.assertIsNotNone(cell.find("mxGeometry"))
                self.assertTrue(cell.get("style"))

    def test_compressed_page(self):
        compressor = zlib.compressobj(wbits=-15)
        payload = quote(ET.tostring(self.model, encoding="unicode"), safe="").encode("ascii")
        encoded = base64.b64encode(compressor.compress(payload) + compressor.flush()).decode()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "packed.drawio"
            path.write_text(f"<mxfile><diagram>{encoded}</diagram></mxfile>")
            self.assertEqual(ET.tostring(read_page(path)).strip(), ET.tostring(self.model).strip())

    def test_bad_page_shapes(self):
        with tempfile.TemporaryDirectory() as temp:
            diagram = Path(temp) / "bad.drawio"
            for value, error in [
                ("<mxfile>", ET.ParseError),
                ("<mxfile><diagram/><diagram/></mxfile>", ValueError),
                ("<!DOCTYPE mxGraphModel><mxGraphModel/>", ValueError),
                ("<mxfile><diagram>not valid base64</diagram></mxfile>", ValueError),
            ]:
                with self.subTest(value=value):
                    diagram.write_text(value)
                    with self.assertRaises(error):
                        read_page(diagram)

    def test_broken_endpoint(self):
        self.model.find(".//object[@id='e0']/mxCell").set("target", "missing")
        self.assertIn("invalid target reference", " ".join(self.check()[0]))

    def test_missing_legend_sample(self):
        root = self.model.find("root")
        root.remove(root.find("object[@id='link-key']"))
        self.assertIn("legend missing an exact sample for data_flow", self.check()[0])

    def test_mismatched_arrowhead(self):
        edge = self.model.find(".//object[@id='link-key']/mxCell")
        edge.set("style", edge.get("style").replace("endArrow=block", "endArrow=open"))
        self.assertIn("legend missing an exact sample for data_flow", self.check()[0])

    def test_bad_canonical_id(self):
        self.model.find(".//object[@id='acquisition']").set("architecture_id", "missing")
        self.assertIn("unknown architecture_id", " ".join(self.check()[0]))

    def test_sibling_overlap_warns(self):
        box = self.model.find(".//object[@id='recorder']/mxCell/mxGeometry")
        box.attrib.update(x="830", y="270")
        errors, warnings = self.check()
        self.assertEqual(errors, [])
        self.assertIn("sibling boxes overlap", " ".join(warnings))

    def test_nested_box_is_not_overlap(self):
        node = self.model.find(".//object[@id='recorder']/mxCell")
        node.set("parent", "processor")
        node.find("mxGeometry").attrib.update(x="0", y="0")
        self.assertEqual(self.check(), ([], []))

    def test_non_finite_geometry(self):
        self.model.find(".//object[@id='processor']/mxCell/mxGeometry").set("x", "nan")
        self.assertIn("invalid geometry", " ".join(self.check()[0]))
