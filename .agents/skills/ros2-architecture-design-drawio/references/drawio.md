# Design and deliver Draw.io views

## Choose the views

| View | Question it answers |
| --- | --- |
| System context | Who operates the system and which devices or services does it interact with? |
| Functional architecture | Which subsystems own sensing, state, planning, control or application logic? |
| Interface detail | Who produces and consumes each important topic, service or action in this profile? |
| Sequence, startup, or deployment | In what order does a flow occur, or where do the relevant processes run? |
| Robot hardware and connections | Which parts are fitted, where are they, and how are power, data and motion connected? |
| TF and sensor frames | Which transforms are published, by whom, and where does each sensor report its measurements? |

Start with a context or subsystem overview. Add dedicated views for important paths and independent responsibilities. For a physical robot, use a labeled assembled view when an appropriate image is available. Add a parts or connections view where the evidence supports it. Keep vendor-provided kit accessories distinguishable from fitted components and simulated equivalents.

## Visual grammar

- Give each view a descriptive title and identify its profile or scope. Use grouped layers or swimlanes for meaningful boundaries such as application, control, ROS middleware, simulation, and hardware. Use the subset that fits the project.
- Assign visual styles according to the project's actual component types, responsibilities, or execution boundaries. Use a consistent fill, border, or shape for the same meaning across views. Show subsystem, process, machine, or hardware membership with named containers or explicit labels. When a color denotes component type, the container or label still identifies where that component belongs. Mark conditional components or launch profiles by name. When an element runs inside another subsystem, show that placement independently of its role. For example, put a ROS 2 controller inside the named Gazebo process boundary if it is loaded there.
- Include an editable legend in a reserved area inside every page, within the exported image bounds. For each visual category used in the view, show a labeled swatch using the same fill, border, and shape. For each connection style used, show a labeled arrow with the same line pattern and arrowhead, and explain direction when it carries meaning. Also show the boundary style when it encodes membership and its meaning is not already clear from the diagram's labels. Use only patterns that appear in that view. Convey meaning with headings, labels, shapes, or line patterns as well as color.
- Follow a clear reading direction. Place containers and components on a grid with space for the longest names, arrowheads, and labels. Keep connectors out of unrelated shapes and reserve separate routes for opposing flows. Place edge labels in clear space beside their own connectors, away from elbows, crossings, arrowheads, and unrelated borders. Wrap long technical identifiers at natural boundaries such as a slash while preserving their spelling. Increase spacing, simplify the overview, or split the view if the labels still crowd each other. Separate commands, feedback, data reads and TF parent-child relationships if a joint view would obscure their semantics. Show topics as labeled links for simple paths and as nodes when fan-in or fan-out matters. Summarize secondary interfaces in the index or a companion table.
- Use images and logos where they help identify parts or explain a physical layout. Use user-provided or appropriately reusable upstream media, favoring a manufacturer, project or standards body as the source. Save used external assets under `docs/figures/` with descriptive names. Record original URL or provenance, attribution, and reuse conditions if stated in `docs/figures/README.md`. Use native shapes and text if the source, identity, or reuse status is unclear.

## Author and check

- Produce native editable Draw.io shapes and connectors. Follow the [Draw.io XML essentials](https://raw.githubusercontent.com/jgraph/drawio-mcp/main/shared/xml-essentials.md) for XML authoring or convert Mermaid with Draw.io for views that fit its layout. If a local asset is embedded in a diagram, retain the corresponding source under `docs/figures/` so it can be updated and attributed.
- Save each view as a single-page `.drawio` file and export its paired `.png` to `docs/architecture/`. Author native XML locally. Use the local file workflow of the recommended Draw.io skill when available. Export PNGs with embedded editable source through Draw.io Desktop running locally. The bundled exporter accepts a `DRAWIO_BIN` environment variable or an explicit `--drawio` path.
- Review the rendered result after any automatic layout or routing pass. Reserve the legend area while laying out the graph so rerouting cannot occupy it.
- Verify that every significant block and arrow matches a source or a stated design choice. Check for unintended duplicates, reversed directions, and mixed profiles. Mark repeated appearances of the same component when showing separate flows. Open every exported PNG at its expected documentation width and at native size. Trace each flow, checking for overlapping components, clipped text, edges crossing boxes or labels, and arrows that are hard to associate with their targets. Compare each legend sample to the diagram styles and check that all samples and labels are fully visible. Adjust the editable source and re-export any PNG that fails this review. Link the final artifacts and relevant evidence from `docs/architecture/README.md` in the target project.
