# Architecture model and traceability

Use architecture.json in the selected output directory (docs/architecture/ by default) to share evidence, identities and scope across several views. A one-off diagram can use an internal view plan. The [JSON Schema](../schemas/architecture.schema.json) defines the 1.0 file format. Use null in nullable fields for unknown or undecided values. Keep ROS names as observed or specified. See the [software-only example](../tests/fixtures/software_only/architecture.json).

| Collection | Purpose |
| --- | --- |
| profiles | Launch variants, entry points, effective arguments, assumptions and status |
| entities | Stable IDs, name, kind, category, profile membership, optional parent and deployment references |
| interfaces | Name and type, N:M endpoints, semantics, profiles and evidence |
| relations | Explicit contains, refines, depends_on, deployed_on, implements, maps_to or tf_parent_of relationships |
| evidence | Evidence kind, reference and optional date, line and inference reason |
| views | Stable ID, viewpoint, levels, scope, profile membership, referenced items and optional layout and filename |

Every entity, interface and relation needs evidence or an explicit proposed/unverified status. Evidence can include contradictory observations. Preserve source, runtime and proposal context, and document why a view chooses one interpretation. Keep each entity's physical or executable identity distinct from its function. Use properties for project-specific metadata and semantics for interface details.

Membership is explicit. Endpoints inherit interface profiles unless narrowed. Each endpoint must exist in its applicable profiles. View references must share a profile with the view. A view can omit endpoints or interfaces outside its scope when the limitation is clear. Use separate views for incompatible conditions and a labeled comparison when requested. Scope TF parent relations to the selected profile.

Keep canonical IDs across renames and revisions. Never allocate a removed ID to a different element. A diagram-local mxCell ID identifies an appearance. To link appearances to the model, use native editable custom properties architecture_id, entity_kind, profile_id, evidence_ref and view_id on the Draw.io object. architecture_id may identify an entity, interface or relation, so keep IDs distinct across those three collections. Record refinement using parent_view_id and typed model relationships. Link views in the project index.

## Update a view

Update affected records and evidence, then identify views referencing changed entities, interfaces, relations or profiles. Review parent/child views when the scope changes. Retain the canonical ID and linked filename across a rename. Remove stale references for deleted entities. Compare with edited .drawio files and preserve user geometry or record disagreements before changing the view. Validate and re-export the affected files, then update the index. The model and Draw.io files support manual updates and selective export. Automatic rendering and round-trip synchronization are future work.
