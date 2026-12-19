# Discover the ROS 2 architecture

## Scope and evidence

- Identify the actors, tasks, external systems, ROS distribution, execution environment, and relevant launch profiles. Include hardware, simulation, and mixed profiles only where the project uses or proposes them. Ask about missing requirements only when they materially change the design. Make reversible assumptions explicit.
- For an existing system, start from project documentation, manifests, executables and entry points, launch files and included launch files, parameters, custom `.msg`, `.srv` and `.action` files, composition, URDF or Xacro, controller configs, and deployment files as applicable. Resolve names in the selected profile, including namespaces, remaps, parameter overrides, and conditional components.
- Inspect a running graph when one is already available or the user requests it. Typical read-only evidence includes `ros2 node list`, `ros2 node info <node>`, `ros2 topic info <topic> -v`, `ros2 service info <service>` where supported, `ros2 action info <action>`, and TF captures. Record the profile and capture date. Keep a documentation pass read-only with respect to the robot and its actuators.
- For a proposed system, start with required capabilities and constraints. Allocate ownership of state, command paths, sensing and safety responsibilities before assigning nodes. Record platform, interface, timing and deployment decisions when the requirements support them. Mark design choices and unresolved alternatives as proposed.
- For physical hardware, use the exact model and revision where known. Use the vendor parts list, assembly drawings and board documentation, plus user-provided evidence. Label variant-dependent items and ambiguous wiring. A simulator model is evidence for its simulated geometry, joints, plugins, and interfaces. Use physical evidence for part numbers, connectors, wiring, and fitted options.

## Information to carry into the diagrams

| Subject | Evidence to capture |
| --- | --- |
| Boundaries and responsibilities | Actors, system boundary, subsystems, owned state, host or process boundaries where meaningful |
| ROS 2 graph | Node responsibility and runtime name, interface kind and full name, publisher/subscriber or client/server, profile and condition |
| Semantics | Message, service or action type, units, frame, timestamp, QoS, and rate only where pertinent and evidenced |
| Bring-up and deployment | Launch entry points, modes, component containers, host placement, startup and lifecycle dependencies that affect operation |
| Motion, sensing and TF | Command and feedback paths, relevant controllers or bridges, parent and child frames, broadcaster, static or dynamic provenance |
| Physical robot | Components, location, function, power and data connections when verified, and counterpart in software or simulation when applicable |

Use the evidence labels **source-defined**, **runtime-observed**, **vendor-documented**, **proposed**, and **unverified** where the distinction affects interpretation. Retain paths or links for consequential claims. For a graph that differs by mode, show the selected mode on each diagram or create separate views. Keep interfaces and package dependencies in separate views when both are needed.

Inspect visible workspaces and overlays, including package.xml, CMakeLists.txt, setup.py/setup.cfg, plugin declarations, Python/XML/YAML launch files, SDF/SRDF, controllers, bridges and Docker/Compose/systemd when present. Record the selected launch entry point, argument values and conditional branches. Keep unresolved substitutions visible.

For runtime observations record date, namespace, profile, domain and environment where known. Use graph and TF inspection only. Keep launch, goals, publication, parameter changes, firmware and actuator operations outside the documentation pass. Scope conclusions to the observed graph.

Record conflicting observations separately, including the profile and source of each. Keep an inference reason for deductions. Use the [ROS semantics](ros2-semantics.md) and [model](architecture-model.md) when maintaining cross-view traceability.

## Evidence when inputs are limited

| Available evidence | What to deliver and record |
| --- | --- |
| Source or launch files, no running graph | Resolve supported names and conditions. Label the result source-defined and runtime unobserved. Record unresolved wiring, effective names, QoS or rates as unverified. |
| Partial runtime graph | Record profile, capture context and observed endpoints. Mark the remaining graph and any conflicting observations explicitly. |
| Requirements only, no source or runtime | Deliver a proposed architecture. Identify the requirement behind each major choice, assumptions and unresolved facts. |
| No local Draw.io Desktop | Deliver the editable pages and record export pending in the index. |

Ask only for a decision that materially changes the requested scope. Use a documented, reversible assumption or record the gap for other missing details.
