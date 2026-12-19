# Layout patterns

| View | Arrange by |
| --- | --- |
| CTX | System at the center or between external inputs and outcomes |
| FUNC / SW | Responsibility layers or subsystem lanes |
| STRUCT / PKG | Composition tree or directed package dependency layers |
| PHY / ELEC | Physical boundaries and buses, with data and power paths distinguishable |
| ROS / DATA | Main producer-to-consumer flow or subsystem lanes |
| DEP | Host, VM, process and component container boundaries |
| TF | Top-down parent-to-child tree or forest |
| SEQ / STATE | Vertical lifelines and time, or labeled transitions around states |
| SAFE / NET / SIM | Supervision paths, network segments or real/simulated boundaries |
| REQ / ALG | Requirement-to-element mapping or the algorithm's relevant control/data flow |

Group by responsibility and execution as separate dimensions. Reserve lanes for opposing flows, labels and the legend. Put labels near their connectors, clear of elbows, crossings and endpoints. Wrap long names at natural boundaries while preserving spelling. Give labels enough space, then split by profile, subsystem or interaction when width still prevents legibility.
