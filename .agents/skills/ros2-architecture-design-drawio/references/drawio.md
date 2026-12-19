# Author and deliver Draw.io views

Start from [a native template](../assets/templates/base.drawio) and apply the [visual rules](visual-design-system.md). Use editable text, vertices and edge geometry. See the [Draw.io XML essentials](https://raw.githubusercontent.com/jgraph/drawio-mcp/main/shared/xml-essentials.md) for native XML authoring. Keep all project authoring and rendering local.

Write a single-page .drawio per view to the user's chosen directory, defaulting to docs/architecture/. For new views use names such as 01-L0-CTX-system-context.drawio or 05-L3-ROS-interfaces-simulation.drawio. Preserve linked filenames and record a stable view ID independently. Retain the editable source when exporting a paired PNG.

Use external media when it identifies a fitted part or explains a physical layout. Use appropriately reusable sources and keep the original assets actually used in docs/figures/. Record provenance, attribution and reuse terms in docs/figures/README.md. Distinguish real devices, simulated equivalents and optional accessories.

In the output directory's README.md, record the path relative to the project root when possible, the evidence mode, scope, known ROS distribution, as-is/to-be status, launch profiles, sources and unresolved questions. Index views by ID, viewpoint, levels, question, profile and parent. Link actual artifacts and record validation and export status.

Follow [validation and export](validation.md) before publishing.
