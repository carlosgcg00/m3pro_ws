---
name: ros2-architecture-design-drawio
description: Design, document, or update ROS 2 architectures as editable Draw.io diagrams. Use for ROS 2 requests such as "diagrama de arquitectura", "ros2 graph", "rqt_graph", "diagrama de nodos y topics", ".drawio", or "documentar mi workspace", including context, interfaces, QoS, deployment, TF, lifecycle and simulation views. Skip generic non-ROS diagrams, ROS 1-only work, standalone CLI troubleshooting, and code-only requests without a diagram or architecture documentation.
---

# Design ROS 2 architectures in Draw.io

Use the selected project as the evidence source and output root. Use English for diagram titles, labels, filenames and the index by default. Switch languages only on explicit request. Preserve ROS identifiers. Support software-only, physical, simulated, distributed and multi-robot projects without assuming a robot, distribution or package stack.

1. **Establish scope and evidence.** Follow [architecture discovery](references/architecture.md) and [ROS 2 semantics](references/ros2-semantics.md). Ask only when a missing decision materially changes the deliverable, such as as-is versus to-be or the choice between incompatible launch profiles. Proceed with a stated assumption or an explicit evidence gap for other missing details. Inspect an available or requested runtime graph with read-only queries. Label static-only results **source-defined; runtime unobserved** and record unconfirmed behavior. With requirements alone, label the design **proposed** and identify assumptions and unresolved facts. Mark partial runtime observations with their scope.
2. **Choose and refine views.** Use the [viewpoint, template and example index](references/viewpoints.md) and [abstraction levels](references/abstraction-levels.md). Default to standard depth for full documentation. Honor single-view requests and split incompatible launch profiles. Aim for at most 18 architectural vertices and 24 connectors per view. When scope permits, split by subsystem or question if density or crossing lines reduce legibility. For a requested single page, summarize secondary detail and record omissions in the index.
3. **Maintain identity.** Consult the [architecture model](references/architecture-model.md) for multi-view runs and repeatable updates. Use a lightweight plan for a single view. Preserve canonical IDs, effective names, endpoint roles, manual geometry and unrelated files. Review views affected by model or evidence changes.
4. **Author and deliver locally.** Follow the [visual system](references/visual-design-system.md), [layout patterns](references/layout-patterns.md), and [Draw.io workflow](references/drawio.md). Produce one native editable page per requested view with a matching editable legend. Use docs/architecture/ by default or the user's requested directory. Create or update README.md in that directory for every delivery, including a single view or a scoped edit. Keep unrelated index entries intact. A request for one Draw.io view limits the number of diagrams. Skip the index only if the user explicitly rules out supporting files. Record the actual output path (relative to the project root when possible), view scope, profiles, evidence mode, assumptions and validation status. Keep used external assets and provenance in docs/figures/ unless directed elsewhere.
5. **Validate, export and review.** Use the commands below. Before export or delivery, confirm the index exists, resolve all model and diagram errors, and address or explain warnings. Inspect exported previews at native size and publication width. Check that connector labels have space on either side and leave line segments and arrowheads visible, including in the legend. Repair the editable file and re-export changes. If Desktop is unavailable, deliver editable files and record previews as export pending.

The bundled visual system governs palettes, shapes, layout and legends. The local drawio skill supplies command and XML mechanics. The local ros2-engineering-skills supplies ROS 2 discovery techniques. Apply the bundled conventions when companion guidance differs. User-specified requirements take precedence.

Run from the target project root. Set skill to the installed skill directory and output to the chosen documentation directory. With a single-model-free view, skip model validation and omit --model. Pass individual .drawio paths for scoped updates so unrelated previews stay intact.

```bash
skill=.agents/skills/ros2-architecture-design-drawio
output=docs/architecture
test -s "$output/README.md"
python3 "$skill/scripts/validate_architecture.py" "$output/architecture.json"
python3 "$skill/scripts/validate_diagram.py" "$output" --model "$output/architecture.json"
python3 "$skill/scripts/export_png.py" "$output"
python3 "$skill/scripts/validate_diagram.py" "$output" --require-png
```

Validation uses Python 3.9+. PNG export needs local Draw.io Desktop via PATH, DRAWIO_BIN, or --drawio, including the Windows executable on WSL. Run the final PNG check when previews are expected. See [validation](references/validation.md) for the visual checks and deliverable status.
