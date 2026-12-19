# Abstraction levels

These levels describe the amount of detail. Select a viewpoint separately to decide which question the diagram answers.

| Level | Scope | Example |
| --- | --- | --- |
| L0 System context | System boundary, actors, environment, external inputs and outcomes | An operator submits measurements and receives a report |
| L1 System architecture | Subsystems, ownership and fundamental dependencies | Acquisition passes samples to processing |
| L2 Component architecture | Concrete nodes, packages, executables, devices and execution boundaries | A component container loads two processing plugins |
| L3 Interfaces and interactions | Contracts, endpoints, TF, protocols, sequences and relevant QoS | Two consumers subscribe to a named typed interface |
| L4 Implementation | Requested algorithm, classes, firmware, state machine or data structure | A filtering component updates its internal state |

A focused TF or deployment view can combine L2–L3 directly. Refine a single subsystem when its details crowd the overview, require different evidence or answer a new question. Keep parent scope and canonical IDs in the child view. When different entities realize a parent responsibility, record a typed relationship with evidence. Link parent and child in the index.
