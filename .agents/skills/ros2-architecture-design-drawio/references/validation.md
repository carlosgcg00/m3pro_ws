# Validate and export

Use Python 3.9+ for the standard-library validators. Run from the project root and adjust the skill path if needed.

```bash
skill=.agents/skills/ros2-architecture-design-drawio
output=docs/architecture
python3 "$skill/scripts/validate_architecture.py" "$output/architecture.json"
python3 "$skill/scripts/validate_diagram.py" "$output" --model "$output/architecture.json"
python3 "$skill/scripts/export_png.py" "$output"
python3 "$skill/scripts/validate_diagram.py" "$output" --require-png
```

Set output to the user-requested directory when it differs from the default. Omit the model command and option for lightweight views. Supply explicit .drawio filenames to inspect or export a subset. Both validators exit nonzero on errors, with warnings for work that still needs review. Pass --allow-placeholders only when checking reusable templates. Use --tokens for a project palette in the same JSON-compatible YAML format.

## Semantic and XML review

- Confirm the scope, profile, levels, responsibilities, effective names, roles and evidence. Check that refinements and different views tell the same story. Keep build dependencies distinct from graph edges, and simulation and proposals clearly scoped.
- The model validator checks schema shape, unique IDs, references, profile scope, endpoint role compatibility, required evidence states, and cycles in entity/view hierarchies and typed containment, refinement and TF relations.
- The diagram validator reads native XML and Draw.io's compressed single-page format. It checks cell IDs, parent and terminal references, geometry, unresolved double-braced template placeholders and canonical IDs if a model is supplied. Tagged style checking uses the editable custom properties category or connector. Tag each legend sample with legend=1 and the same category or connector. Give variants a descriptive style_variant only when justified, with a matching legend. For legacy diagrams with untagged styles, review the legend manually. Layout warnings identify likely sibling overlaps or bounds issues. Use allow_overlap=1 for intentional overlap. Density warnings flag more than 18 architectural vertices or 24 connectors. Headers, text labels, legend samples and cells tagged diagram_role=decoration are excluded. Review routing and crossings in the exported image.
- Confirm the project index links real artifacts and the sources behind consequential claims.

## PNG and visual review

- The exporter requests embedded editable XML from local Desktop and checks PNG signature, dimensions and end marker before replacing each preview. Use --drawio or DRAWIO_BIN to select Desktop, including a Windows path mounted in WSL. Verify source embedding by opening the exported PNG in Draw.io and checking that the objects remain individually editable.
- Review every preview at native size and intended display width. Inspect wrapping, clipping, page bounds, labels, crossing/ambiguous routes, contrast and the legend. Check arrow directions and samples against the exact rendered styles. Fix the editable file and repeat export and review.
- Record completed checks, actual output directory, and evidence mode in the index. Use export pending if local Desktop cannot produce a PNG and record visual review separately. Missing or older PNGs become errors with --require-png.

## Repository tests

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scripts python3 -m unittest discover -s tests -v
DRAWIO_INTEGRATION=/path/to/drawio PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scripts python3 -m unittest discover -s tests -p test_export_png.py -v
```

The tests cover generic fixtures, XML and model errors and atomic replacement with a simulated exporter. The second command enables a real Desktop smoke test. Verify library import in Desktop and review representative renders manually.
