# Visual design system

Use [design-tokens.yaml](../assets/design-tokens.yaml) for the versioned palette, typography, spacing and connector conventions. It uses JSON syntax within YAML 1.2 so Python can read it without PyYAML. Choose semantic categories by type. Indicate membership with labeled boundaries and evidence or condition with text. Verify contrast and meaning at publication width, including without color.

| Element | Editable shape |
| --- | --- |
| System / subsystem | Titled boundary with visually subordinate fill |
| Host / process / container | Boundary labeled with execution type and name |
| ROS node | Rounded rectangle with software palette |
| Device / sensor / actuator | Straight rectangle with the corresponding category |
| Topic | Capsule when represented as a vertex |
| Service / action | Labeled block explicitly identifying its interface kind |
| TF frame | Simple text-labeled rectangle with a parent-to-child connector |
| External actor / service | Labeled actor or external block |
| Evidence note | Native text or note with a concise status or assumption |

Map category fill, stroke and text to fillColor, strokeColor and fontColor. Use fontFamily, fontSize and strokeWidth for typography and width. Use whiteSpace=wrap and html=1 for labels. Map connector stroke and width to strokeColor and strokeWidth, solid to dashed=0, dashed to dashed=1 with dashPattern=3 3, and dotted to dashed=1 with dashPattern=1 3. Use startArrow and endArrow as defined by each token. Encode direction appropriate to the evidence and use explicit labels. For a justified arrow variant, record the meaning and use an identical sample. Formal UML or SysML uses its own notation.

Keep a lightweight header with project, title, scope, view ID, level and profile. Place revision and parent in the footer where useful. Reserve a legend area in every diagram. Copy the actual shapes, boundaries and connectors as labeled samples. Match geometry conventions, fill, border, pattern and arrowheads. Prefer orthogonal routes, native text and consistent sizing. Match connector label placement and spacing in the legend.

Center an inline label on a straight segment. Map edge_label_padding to Draw.io labelPadding=8 and use defaultLabelBackgroundColor=page to give the text clear space on both sides. Preserve visible line segments and arrowheads. If a label crowds an elbow, crossing, or endpoint, lengthen the straight segment or place it just above or beside the connector. Wrap long labels at natural breaks and check the result at publication width.

Start with [the base template](../assets/templates/base.drawio) or a variant in the same folder. Replace all double-braced template placeholders and layout guides. Use **File → Open Library From → Device** to open [the shape library](../assets/ros2-shape-library.xml). Its shapes use native Draw.io primitives and this repository's tokens. Use the template styles or the library to start a view. For theme changes, update the token file and the matching styles and legends together. Validate with the selected token file.

[Draw.io custom library format and import documentation](https://www.drawio.com/docs/reference/format-custom-shape-library/)
