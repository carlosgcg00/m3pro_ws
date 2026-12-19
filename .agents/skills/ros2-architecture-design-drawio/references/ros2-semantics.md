# ROS 2 semantics

| Element | Capture when relevant and evidenced |
| --- | --- |
| Package / executable | Manifest name, path, build type, dependency kind, executable or entry point |
| Node | Effective name, namespace, responsibility, launch profile and instance identity |
| Process / component | Executable, plugin class, component container, process, host and observed PID if relevant |
| Topic | Resolved name, message type, publisher and subscriber roles |
| Service / action | Resolved name, interface type, client and server roles |
| TF | Parent, child, broadcaster, static/dynamic status and activation condition |
| Parameter | Owner, effective or proposed value, unit, override source |
| QoS | Per-endpoint reliability, durability, history and depth, with other policies when consequential |
| Launch / lifecycle | Entry point, arguments, includes, conditions, manager and documented transitions |
| Controller / hardware | Command and state interfaces, device revision, function, transport and evidence |
| Network / safety | Host, domain, RMW, bridge, segment, mechanism, trigger and authority where known |

Track declared and resolved names, including private names. Resolve namespaces, scoped remaps and launch arguments per profile. Retain the unresolved expression when substitutions are incomplete. A package, executable, node instance, component and process are distinct even if they share names.

Model ROS interfaces with endpoints and explicit roles. Use an edge label for a simple topic flow or a topic shape when fan-out/fan-in matters. Give service and action paths distinct labels and show requests, responses, goal, feedback and result when the question requires them. Use parent-to-child arrows in a TF view and identify the broadcaster when supported. Keep commands, feedback and safety paths distinguishable. Capture units, frame IDs, types, rates and timing from evidence.

Give multi-robot instances distinct IDs even if they share executables. Show cross-domain traffic where bridge configuration or observation supports it. A supervision view describes mechanisms and evidence, without asserting a certification.

## Common patterns worth distinguishing

- **Nav2 and ros2_control.** Trace the action, velocity reference and controller for the selected launch. Represent ros2_control command and state interfaces separately from ROS topics. Identify the configured Controller Manager and controller plugin, then follow the hardware interfaces and feedback where evidenced. [ros2_control architecture](https://control.ros.org/jazzy/doc/getting_started/getting_started.html)
- **Lifecycle.** Separate the manager, service request, transition and resulting state. Mark a successful startup path as such and avoid inferring that a node was observed active from its launch configuration. [ROS 2 managed nodes](https://design.ros2.org/articles/node_lifecycle.html)
- **Composition.** Distinguish the host, process and component container from the loaded node instances and plugin classes. Show intra-process delivery only when configured and relevant. [ROS 2 composition](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Concepts/Intermediate/About-Composition.rst)
- **micro-ROS.** Show the MCU client, Micro XRCE-DDS transport and Agent as distinct elements. The topic view can show logical publisher and subscriber roles while the deployment/network view shows the Agent-mediated transport. [micro-ROS architecture](https://micro.ros.org/download/2019-11-01_ROSCon_micro-ros.pdf)
- **QoS.** Mark incompatible requested/offered policies at the endpoints. A best-effort publisher and reliable subscriber share a topic name but cannot match on reliability. Keep the requested subscription visible with an incompatibility annotation and show data arrows only for matching delivery. [ROS 2 QoS compatibility](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Concepts/Intermediate/About-Quality-of-Service-Settings.rst#qos-compatibilities)
