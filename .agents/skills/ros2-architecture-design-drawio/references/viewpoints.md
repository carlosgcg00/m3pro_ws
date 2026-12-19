# Select views

| ID | Viewpoint | Levels | Design question | Template | Worked example |
| --- | --- | --- | --- | --- | --- |
| CTX | System Context | L0 | What is inside, outside and exchanged? | [Template](../assets/templates/context.drawio) | [Example](../examples/ctx-context.drawio) |
| FUNC | Functional | L1–L2 | Which subsystem owns each responsibility or state? | [Template](../assets/templates/functional.drawio) | [Example](../examples/func-functional.drawio) |
| STRUCT | System Decomposition | L1–L2 | What composes the system? | [Template](../assets/templates/structural.drawio) | [Example](../examples/struct-structural.drawio) |
| PHY | Physical | L2–L3 | Which devices are fitted and connected? | [Template](../assets/templates/physical.drawio) | [Example](../examples/phy-physical.drawio) |
| ELEC | Electrical / Power | L2–L3 | How do supported power and signal paths connect? | [Template](../assets/templates/electrical.drawio) | [Example](../examples/elec-electrical.drawio) |
| SW | Software Components | L2–L3 | Which components exist and how do their responsibilities relate? | [Template](../assets/templates/software.drawio) | [Example](../examples/sw-software.drawio) |
| PKG | Package Dependencies | L2–L4 | What are the build, execution or test dependencies in the manifests? | [Template](../assets/templates/package-dependencies.drawio) | [Example](../examples/pkg-package-dependencies.drawio) |
| ROS | ROS Communication | L2–L3 | Which endpoints interact on which ROS interfaces? | [Template](../assets/templates/communication.drawio) | [Example](../examples/ros-communication.drawio) |
| DEP | Deployment | L2–L3 | Where does each executable, process or component run? | [Template](../assets/templates/deployment.drawio) | [Example](../examples/dep-deployment.drawio) |
| TF | Coordinate Frames | L2–L3 | Which frames and transforms exist and who broadcasts them? | [Template](../assets/templates/tf.drawio) | [Example](../examples/tf-tf.drawio) |
| DATA | Data Flow | L1–L3 | How does information move and change? | [Template](../assets/templates/data-flow.drawio) | [Example](../examples/data-data-flow.drawio) |
| SEQ | Sequence / Startup | L3–L4 | What happens in what order? | [Template](../assets/templates/behavior.drawio) | [Example](../examples/seq-behavior.drawio) |
| STATE | State / Lifecycle | L3–L4 | What drives state transitions? | [Template](../assets/templates/lifecycle.drawio) | [Example](../examples/state-lifecycle.drawio) |
| SAFE | Safety / Supervision | L1–L3 | Which evidenced mechanism addresses a condition or failure? | [Template](../assets/templates/safety.drawio) | [Example](../examples/safe-safety.drawio) |
| REQ | Requirements Mapping | L0–L3 | Which elements address stated requirements? | [Template](../assets/templates/requirements.drawio) | [Example](../examples/req-requirements.drawio) |
| NET | Network Architecture | L2–L3 | Which hosts, segments, domains and bridges communicate? | [Template](../assets/templates/network.drawio) | [Example](../examples/net-network.drawio) |
| SIM | Simulation / HIL | L2–L3 | Which responsibilities are simulated and where are the boundaries? | [Template](../assets/templates/simulation.drawio) | [Example](../examples/sim-simulation.drawio) |
| ALG | Algorithm Detail | L4 | How does the requested implementation work? | [Template](../assets/templates/algorithm.drawio) | [Example](../examples/alg-algorithm.drawio) |

Use the matching template as a starting point and the worked example for layout and legend details. The shared [base template](../assets/templates/base.drawio) supports custom views.

Start with the user's questions and evidence. Skip unsupported or irrelevant views. Keep runtime interfaces apart from package dependencies and split incompatible configurations. Use formal UML or SysML labels only for diagrams that follow the corresponding notation.

| Depth | Typical scope |
| --- | --- |
| overview | Context, function and one relevant follow-up, often 2–3 views |
| standard | Main structure and evidence-backed interface or execution views, often 5–8 |
| detailed | Further refinement where warranted, sometimes 10 or more |
| custom | Explicit selection of levels, subsystems, views or launch profiles |

The counts are illustrative. Start with an overview unless the user scoped the request to a specific detail. Use a child view for distinct questions, profiles or scales. Record relevant omissions in the project index.

For each planned view record its stable ID, title, viewpoint, levels, question, scope, profile, parent view, entity/interface references, layout, output filename and evidence. Choose a [layout](layout-patterns.md) after the selection.

Aim for at most 18 architectural vertices and 24 connectors per view. Split the graph by question, profile or responsibility when the density warning or visual review identifies a problem. The [large-graph fixture](../tests/fixtures/large_graph/architecture.json) illustrates refinement into child views.
