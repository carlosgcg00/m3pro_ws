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
