#!/usr/bin/env python3
"""Check an architecture JSON model against its schema and cross-references."""

import argparse
import json
from pathlib import Path
import re
import sys
from graphlib import TopologicalSorter, CycleError

SCHEMA = Path(__file__).resolve().parents[1] / "schemas" / "architecture.schema.json"
DOMAINS = ("profiles", "entities", "interfaces", "relations", "evidence", "views")
TYPES = {"object": dict, "array": list, "string": str, "null": type(None), "integer": int}
ENDPOINT_ROLES = {
    "topic": {"publisher", "subscriber"},
    "service": {"client", "server"},
    "action": {"client", "server"},
    "tf": {"parent", "child", "broadcaster"},
}


def read_json(path):
    def unique_keys(pairs):
        record = {}
        for key, value in pairs:
            if key in record:
                raise ValueError(f"Duplicate JSON key: {key}")
            record[key] = value
        return record

    def reject_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=unique_keys,
        parse_constant=reject_constant,
    )


def schema_errors(value, rule, definitions, path="$"):
    """Evaluate the JSON Schema keywords used by the bundled schema."""
    if "$ref" in rule:
        yield from schema_errors(value, definitions[rule["$ref"].split("/")[-1]], definitions, path)
        return
    expected = rule.get("type")
    if expected:
        names = [expected] if isinstance(expected, str) else expected
        if type(value) not in [TYPES[name] for name in names]:
            yield f"{path}: expected {' or '.join(names)}"
            return
    if "const" in rule and value != rule["const"]:
        yield f"{path}: expected schema version {rule['const']}"
    if "enum" in rule and value not in rule["enum"]:
        yield f"{path}: expected one of {', '.join(rule['enum'])}"
    if isinstance(value, str):
        if len(value) < rule.get("minLength", 0) or not re.search(rule.get("pattern", ""), value):
            yield f"{path}: expected non-blank text"
    if type(value) is int and "minimum" in rule and value < rule["minimum"]:
        yield f"{path}: expected a value of at least {rule['minimum']}"
    if isinstance(value, dict):
        fields = rule.get("properties", {})
        for key in rule.get("required", []):
            if key not in value:
                yield f"{path}.{key}: required"
        for key, item in value.items():
            if key in fields:
                yield from schema_errors(item, fields[key], definitions, f"{path}.{key}")
            elif rule.get("additionalProperties") is False:
                yield f"{path}.{key}: unknown field"
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            yield f"{path}: expected at least {rule['minItems']} item(s)"
        if rule.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            yield f"{path}: duplicate items"
        if "items" in rule:
            for index, item in enumerate(value):
                yield from schema_errors(item, rule["items"], definitions, f"{path}[{index}]")


def validate(model):
    schema = read_json(SCHEMA)
    errors = list(schema_errors(model, schema, schema["$defs"]))
    warnings = []
    if errors:
        return errors, warnings

    records = {}
    for domain in DOMAINS:
        records[domain] = {}
        for item in model.get(domain, []):
            item_id = item["id"]
            if item_id in records[domain]:
                errors.append(f"{domain}: duplicate ID {item_id}")
            records[domain][item_id] = item
    canonical_ids = set()
    for domain in ("entities", "interfaces", "relations"):
        for identity in records[domain]:
            if identity in canonical_ids:
                errors.append(f"Ambiguous diagram ID shared across domains: {identity}")
            canonical_ids.add(identity)

    def check_ref(label, domain, identity, profiles=None, partial=False):
        target = records[domain].get(identity)
        if target is None:
            errors.append(f"{label}: unknown {domain} ID {identity}")
        elif profiles is not None:
            available = set(target["profile_ids"])
            compatible = bool(profiles & available) if partial else profiles <= available
            if not compatible:
                errors.append(f"{label}: {identity} is outside the selected profiles")
        return target

    def check_cycles(label, edges):
        graph = TopologicalSorter()
        for parent, child in edges:
            graph.add(child, parent)
        try:
            graph.prepare()
        except CycleError as error:
            errors.append(f"{label}: cycle {' -> '.join(error.args[1])}")

    hierarchy = []
    profile_graphs = {profile: {"contains": [], "refines": [], "tf_parent_of": []}
                      for profile in records["profiles"]}
    parent_views = []
    output_names = set()
    for domain in ("entities", "interfaces", "relations", "views"):
        for identity, item in records[domain].items():
            label = f"{domain}/{identity}"
            profiles = set(item["profile_ids"])
            for profile in sorted(profiles):
                check_ref(label, "profiles", profile)
            for evidence_id in item.get("evidence_ids", []):
                check_ref(label, "evidence", evidence_id)
            if domain != "views" and not item.get("evidence_ids") and item.get("status") not in {"proposed", "unverified"}:
                errors.append(f"{label}: cite evidence or mark proposed/unverified")

            if domain == "entities":
                parent = item.get("parent_id")
                if parent is not None:
                    check_ref(label, "entities", parent, profiles)
                    hierarchy.append((parent, identity))
                    for profile in profiles & profile_graphs.keys():
                        profile_graphs[profile]["contains"].append((parent, identity))
                for deployment in item.get("deployment_refs", []):
                    check_ref(label, "entities", deployment, profiles)

            if domain == "interfaces":
                allowed = ENDPOINT_ROLES.get(item["kind"], {"source", "target", "peer"})
                roles_by_profile = {profile: set() for profile in profiles}
                seen = set()
                for endpoint in item["endpoints"]:
                    endpoint_profiles = set(endpoint.get("profile_ids", profiles))
                    entity, role = endpoint["entity_id"], endpoint["role"]
                    if not endpoint_profiles <= profiles:
                        errors.append(f"{label}: endpoint {entity} uses a profile outside the interface")
                    check_ref(label, "entities", entity, endpoint_profiles)
                    if role not in allowed:
                        errors.append(f"{label}: role {role} is invalid for {item['kind']}")
                    for profile in sorted(profiles & endpoint_profiles):
                        key = (entity, role, profile)
                        if key in seen:
                            errors.append(f"{label}: duplicate endpoint {entity}/{role}/{profile}")
                        seen.add(key)
                        roles_by_profile[profile].add(role)
                expected = allowed - {"broadcaster"}
                for profile, roles in roles_by_profile.items():
                    if not roles:
                        errors.append(f"{label}: no endpoints in profile {profile}")
                    elif item["kind"] in ENDPOINT_ROLES and not expected <= roles:
                        warnings.append(f"{label}: incomplete roles in {profile} ({', '.join(sorted(expected - roles))})")

            if domain == "relations":
                source, target = item["source_id"], item["target_id"]
                for endpoint in (source, target):
                    check_ref(label, "entities", endpoint, profiles)
                for profile in profiles & profile_graphs.keys():
                    if item["kind"] in profile_graphs[profile]:
                        profile_graphs[profile][item["kind"]].append((source, target))

            if domain == "views":
                parent = item.get("parent_view_id")
                if parent is not None:
                    check_ref(label, "views", parent)
                    parent_views.append((parent, identity))
                for field, targets in (("entity_ids", "entities"), ("interface_ids", "interfaces"), ("relation_ids", "relations")):
                    for target in item.get(field, []):
                        check_ref(label, targets, target, profiles, partial=True)
                name = item.get("output_filename")
                if name:
                    if "/" in name or "\\" in name or Path(name).suffix != ".drawio":
                        errors.append(f"{label}: output_filename must be a .drawio basename")
                    if name.casefold() in output_names:
                        errors.append(f"{label}: output filename reused: {name}")
                    output_names.add(name.casefold())
    check_cycles("Entity parent hierarchy", hierarchy)
    check_cycles("View refinement", parent_views)
    for profile, graphs in profile_graphs.items():
        for kind, edges in graphs.items():
            check_cycles(f"{profile}/{kind}", edges)
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    args = parser.parse_args()
    try:
        errors, warnings = validate(read_json(args.model))
    except (OSError, ValueError, RecursionError) as error:
        print(f"ERROR {args.model}: {error}", file=sys.stderr)
        return 1
    for warning in warnings:
        print(f"WARNING {warning}")
    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)
    print(f"{args.model}: {len(errors)} error(s), {len(warnings)} warning(s)")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
