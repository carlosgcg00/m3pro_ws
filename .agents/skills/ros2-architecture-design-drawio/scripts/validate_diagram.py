#!/usr/bin/env python3
"""Check editable Draw.io pages, tagged styles and optional PNG previews."""

import argparse
import base64
import binascii
from graphlib import TopologicalSorter, CycleError
from itertools import combinations
import math
from pathlib import Path
import re
import sys
from urllib.parse import unquote
from xml.etree import ElementTree as ET
import zlib

from export_png import collect_diagrams, png_dimensions
from validate_architecture import read_json, validate as validate_architecture

TOKENS = Path(__file__).resolve().parents[1] / "assets" / "design-tokens.yaml"
MAX_PAGE_BYTES = 16 * 1024 * 1024
MAX_ARCHITECTURE_VERTICES = 18
MAX_ARCHITECTURE_CONNECTORS = 24
PLACEHOLDER = re.compile(r"\{\{\s*[A-Z][A-Z_0-9]*\s*\}\}")
NODE_STYLE = ("fillColor", "strokeColor", "fontColor", "strokeWidth", "shape", "rounded",
              "arcSize", "absoluteArcSize", "dashed", "dashPattern", "perimeter")
EDGE_STYLE = ("strokeColor", "strokeWidth", "dashed", "dashPattern", "startArrow",
              "endArrow", "startFill", "endFill", "startSize", "endSize")
VIEW_FIELDS = {"entities": "entity_ids", "interfaces": "interface_ids", "relations": "relation_ids"}
STYLE_DEFAULTS = {
    "rounded": "0", "absoluteArcSize": "0", "dashed": "0", "strokeWidth": "1",
    "startArrow": "none", "endArrow": "classic", "startFill": "1", "endFill": "1",
    "startSize": "6", "endSize": "6",
}


def xml_root(content):
    if re.search(rb"<!\s*(?:DOCTYPE|ENTITY)\b", content.replace(b"\x00", b""), re.IGNORECASE):
        raise ValueError("DTD and entity declarations are unsupported")
    return ET.fromstring(content)


def read_page(path):
    with path.open("rb") as source:
        content = source.read(MAX_PAGE_BYTES + 1)
    if len(content) > MAX_PAGE_BYTES:
        raise ValueError("XML exceeds the inspection size limit")
    root = xml_root(content)
    if root.tag == "mxGraphModel":
        return root
    diagrams = root.findall("diagram")
    if root.tag != "mxfile" or len(diagrams) != 1:
        raise ValueError("expected exactly one Draw.io page")
    page = diagrams[0]
    model = page.find("mxGraphModel")
    if model is not None:
        return model
    payload = (page.text or "").strip()
    if not payload:
        raise ValueError("page has no editable graph")
    try:
        packed = base64.b64decode("".join(payload.split()), validate=True)
        unzip = zlib.decompressobj(-zlib.MAX_WBITS)
        decoded = unzip.decompress(packed, MAX_PAGE_BYTES + 1)
        if len(decoded) > MAX_PAGE_BYTES or not unzip.eof or unzip.unused_data:
            raise ValueError("invalid or oversized compressed page")
        model = xml_root(unquote(decoded.decode("ascii"), errors="strict").encode("utf-8"))
    except (binascii.Error, zlib.error, UnicodeError) as error:
        raise ValueError(f"unable to inspect compressed page: {error}") from error
    if model.tag != "mxGraphModel":
        raise ValueError("compressed page does not contain editable graph XML")
    return model


def style_properties(text):
    props = dict(STYLE_DEFAULTS)
    for part in text.split(";"):
        key, separator, value = part.partition("=")
        if separator:
            props[key] = value
        elif key:
            props["shape"] = key
    if props["dashed"] == "1":
        props.setdefault("dashPattern", "3 3")
    return props


def semantic_style(props, edge):
    return tuple(
        (key, props.get(key, "").casefold())
        for key in (EDGE_STYLE if edge else NODE_STYLE)
        if key != "dashPattern" or props["dashed"] == "1"
    )


def matches_token(props, token, edge):
    if edge:
        expected = {
            "strokeColor": token["stroke"], "strokeWidth": str(token["width"]),
            "startArrow": token["start_arrow"], "endArrow": token["end_arrow"],
            "dashed": str(int(token["pattern"] != "solid")),
        }
        if token["pattern"] == "dotted":
            expected["dashPattern"] = "1 3"
        elif token["pattern"] == "dashed":
            expected["dashPattern"] = "3 3"
    else:
        expected = {"fillColor": token["fill"], "strokeColor": token["stroke"], "fontColor": token["text"]}
    return all(props.get(key, "").casefold() == value.casefold() for key, value in expected.items())


def geometry_errors(identity, cell):
    vertex = cell.get("vertex") == "1"
    edge = cell.get("edge") == "1"
    geom = cell.find("mxGeometry")
    if (vertex or edge) and geom is None:
        yield f"{identity}: missing mxGeometry"
        return
    if geom is None:
        return
    if edge and geom.get("relative") != "1":
        yield f"{identity}: edge geometry should be relative"
    for part in geom.iter():
        for key in ("x", "y", "width", "height"):
            if key not in part.attrib:
                continue
            try:
                value = float(part.get(key))
                if not math.isfinite(value):
                    raise ValueError()
                if key in {"width", "height"} and value < 0:
                    raise ValueError()
            except ValueError:
                yield f"{identity}: invalid geometry {key}={part.get(key)}"
    if vertex and geom.get("relative") != "1":
        try:
            if min(float(geom.get(key, "0")) for key in ("width", "height")) <= 0:
                yield f"{identity}: vertex width and height must be positive"
        except ValueError:
            pass
    if edge:
        for terminal in ("source", "target"):
            if not cell.get(terminal) and geom.find(f"mxPoint[@as='{terminal}Point']") is None:
                yield f"{identity}: missing {terminal} terminal or point"


def architectural_cell(cell, wrapper):
    return (
        wrapper.get("legend") != "1"
        and wrapper.get("diagram_role") != "decoration"
        and style_properties(cell.get("style", "")).get("shape") != "text"
    )


def density_warnings(cells, wrappers):
    content = [cell for identity, cell in cells.items() if architectural_cell(cell, wrappers[identity])]
    for field, label, limit in (
        ("vertex", "architectural vertices", MAX_ARCHITECTURE_VERTICES),
        ("edge", "architectural connectors", MAX_ARCHITECTURE_CONNECTORS),
    ):
        count = sum(cell.get(field) == "1" for cell in content)
        if count > limit:
            yield f"density: {count} {label} exceed the guideline of {limit}; consider a child view"


def layout_warnings(model, cells, wrappers):
    boxes = {}
    canvas = None
    if model.get("page") == "1" and model.get("pageWidth") and model.get("pageHeight"):
        canvas = tuple(float(model.get(key)) for key in ("pageWidth", "pageHeight"))
        if any(not math.isfinite(value) or value <= 0 for value in canvas):
            raise ValueError("invalid page dimensions")
    for identity, cell in cells.items():
        geom = cell.find("mxGeometry")
        props = style_properties(cell.get("style", ""))
        if cell.get("vertex") != "1" or geom is None or geom.get("relative") == "1":
            continue
        if props.get("shape") == "text" or wrappers[identity].get("diagram_role") == "decoration":
            continue
        boxes[identity] = tuple(float(geom.get(key, "0")) for key in ("x", "y", "width", "height"))
    for identity, (x, y, w, h) in boxes.items():
        parent = cells[identity].get("parent")
        bounds = boxes[parent][2:] if parent in boxes else canvas if cells[parent].get("parent") == "0" else None
        if bounds and (min(x, y) < 0 or x + w > bounds[0] or y + h > bounds[1]):
            yield f"{identity}: box may extend beyond its container or page"
    for first, second in combinations(boxes, 2):
        if cells[first].get("parent") != cells[second].get("parent"):
            continue
        if wrappers[first].get("allow_overlap") == "1" or wrappers[second].get("allow_overlap") == "1":
            continue
        x1, y1, w1, h1 = boxes[first]
        x2, y2, w2, h2 = boxes[second]
        if max(x1, x2) < min(x1 + w1, x2 + w2) and max(y1, y2) < min(y1 + h1, y2 + h2):
            yield f"{first}, {second}: sibling boxes overlap"


def validate_page(model, tokens, architecture=None, allow_placeholders=False, diagram_name=None):
    errors, warnings = [], []
    root = model.find("root")
    if root is None:
        return ["missing mxGraphModel/root"], warnings
    cells, wrappers = {}, {}
    for wrapper in root:
        cell = wrapper if wrapper.tag == "mxCell" else wrapper.find("mxCell")
        if cell is None:
            errors.append(f"{wrapper.tag}: expected an mxCell")
            continue
        identity = wrapper.get("id") or cell.get("id")
        if not identity or identity in cells:
            errors.append(f"missing or duplicate cell ID {identity!r}")
            continue
        if wrapper is not cell and cell.get("id") not in {None, identity}:
            errors.append(f"{identity}: wrapper and mxCell IDs disagree")
        cells[identity], wrappers[identity] = cell, wrapper
    if "0" not in cells or cells["0"].get("parent") is not None:
        errors.append("missing or invalid Draw.io root cell 0")
    if not any(cell.get("parent") == "0" and cell.get("vertex") != "1"
               and cell.get("edge") != "1" for cell in cells.values()):
        errors.append("missing a Draw.io layer")
    for identity, cell in cells.items():
        for link in ("parent", "source", "target"):
            target = cell.get(link)
            if (target is not None and target not in cells) or (link == "parent" and target is None and identity != "0"):
                errors.append(f"{identity}: invalid {link} reference {target!r}")
        errors.extend(geometry_errors(identity, cell))
    try:
        graph = TopologicalSorter()
        for identity, cell in cells.items():
            if cell.get("parent") is not None:
                graph.add(identity, cell.get("parent"))
        graph.prepare()
    except CycleError as error:
        errors.append(f"cell parent cycle: {' -> '.join(error.args[1])}")
    for node in model.iter():
        values = list(node.attrib.values()) + [node.text or ""]
        if not allow_placeholders and any(PLACEHOLDER.search(value) for value in values):
            errors.append(f"{node.get('id', node.tag)}: unresolved template placeholder")
    if errors:
        return errors, warnings

    used, legend = set(), set()
    domains = ("entities", "interfaces", "relations", "profiles", "views", "evidence")
    indexes = {domain: {item["id"]: item for item in architecture.get(domain, [])}
               for domain in domains} if architecture is not None else {}
    named_view = next((view for view in indexes.get("views", {}).values()
                       if view.get("output_filename") == diagram_name and diagram_name is not None), None)
    for identity, cell in cells.items():
        meta = wrappers[identity].attrib
        edge = cell.get("edge") == "1"
        kind = "connector" if edge else "category"
        tag = meta.get(kind)
        is_legend = meta.get("legend") == "1"
        if meta.get("category" if edge else "connector"):
            errors.append(f"{identity}: use a {kind} tag for this cell")
        if tag:
            props = style_properties(cell.get("style", ""))
            definition = tokens["connectors" if edge else "categories"].get(tag)
            if definition is None:
                errors.append(f"{identity}: unknown {kind} {tag}")
            elif not matches_token(props, definition, edge) and not meta.get("style_variant", "").strip():
                errors.append(f"{identity}: style differs from {kind} token {tag}")
            signature = (tag, semantic_style(props, edge))
            (legend if is_legend else used).add(signature)
        elif is_legend:
            errors.append(f"{identity}: legend sample has no semantic tag")
        if is_legend and not (meta.get("label") or cell.get("value", "")).strip():
            errors.append(f"{identity}: legend sample has no label")

        if indexes:
            view = named_view
            if meta.get("view_id"):
                view = indexes["views"].get(meta["view_id"])
                if view is None or (named_view is not None and named_view != view):
                    errors.append(f"{identity}: inconsistent view_id {meta['view_id']}")
            profile = meta.get("profile_id")
            if profile and (profile not in indexes["profiles"] or (view and profile not in view["profile_ids"])):
                errors.append(f"{identity}: inconsistent profile_id {profile}")
            architecture_id = meta.get("architecture_id")
            if architecture_id:
                targets = [(domain, indexes[domain][architecture_id]) for domain in domains[:3]
                           if architecture_id in indexes[domain]]
                if not targets:
                    errors.append(f"{identity}: unknown architecture_id {architecture_id}")
                else:
                    if view and not any(architecture_id in view.get(VIEW_FIELDS[domain], []) for domain, _ in targets):
                        errors.append(f"{identity}: {architecture_id} is outside view {view['id']}")
                    if profile and not any(profile in target["profile_ids"] for _, target in targets):
                        errors.append(f"{identity}: {architecture_id} is outside profile {profile}")
                    if meta.get("entity_kind") and not any(domain == "entities" and target["kind"] == meta["entity_kind"]
                                                           for domain, target in targets):
                        errors.append(f"{identity}: inconsistent entity_kind {meta['entity_kind']}")
            if meta.get("evidence_ref") and meta["evidence_ref"] not in indexes["evidence"]:
                errors.append(f"{identity}: unknown evidence_ref {meta['evidence_ref']}")
    for token, _ in sorted(used - legend):
        errors.append(f"legend missing an exact sample for {token}")
    for token, _ in sorted(legend - used):
        errors.append(f"legend has an unused or mismatched sample for {token}")
    if not used and not legend and not allow_placeholders:
        warnings.append("no semantic style tags found; check the legend manually")
    if not allow_placeholders:
        warnings.extend(density_warnings(cells, wrappers))
    try:
        warnings.extend(layout_warnings(model, cells, wrappers))
    except ValueError:
        errors.append("invalid page dimensions")
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path, help="Draw.io files or directories")
    parser.add_argument("--model", type=Path, help="architecture JSON for canonical ID checks")
    parser.add_argument("--tokens", type=Path, default=TOKENS, help="design tokens in JSON-compatible YAML")
    parser.add_argument("--allow-placeholders", action="store_true", help="check templates during authoring")
    parser.add_argument("--require-png", action="store_true", help="fail if a preview is missing or stale")
    args = parser.parse_args()
    try:
        diagrams = collect_diagrams(args.inputs)
        tokens = read_json(args.tokens)
        architecture = read_json(args.model) if args.model else None
        if args.model:
            model_errors, _ = validate_architecture(architecture)
            if model_errors:
                raise ValueError("invalid model: " + "; ".join(model_errors))
    except (OSError, ValueError, RecursionError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 1

    failed = False
    for diagram in diagrams:
        try:
            model = read_page(diagram)
            errors, warnings = validate_page(model, tokens, architecture, args.allow_placeholders, diagram.name)
            preview = diagram.with_suffix(".png")
            if preview.is_file():
                png_dimensions(preview)
                if preview.stat().st_mtime_ns < diagram.stat().st_mtime_ns:
                    (errors if args.require_png else warnings).append("PNG is older than its source")
            elif args.require_png:
                errors.append("missing PNG preview")
            elif not args.allow_placeholders:
                warnings.append("export pending: missing PNG preview")
        except (OSError, ValueError, KeyError, TypeError, ET.ParseError) as error:
            errors, warnings = [str(error)], []
        failed |= bool(errors)
        for error in errors:
            print(f"ERROR {diagram.name}: {error}", file=sys.stderr)
        for warning in warnings:
            print(f"WARNING {diagram.name}: {warning}")
        print(f"{diagram.name}: {len(errors)} error(s), {len(warnings)} warning(s)")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
