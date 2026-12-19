# Codex skill evaluation

One fresh session per case and variant on Codex CLI 0.177.4, using the same ten [synthetic prompts](cases.json). The baseline was Git revision `7564058`. The middle variant changed only the description. The candidate combined the new description, workflow and resources before the final targeted index clarification.

| Check | Baseline | Description only | Candidate |
| --- | ---: | ---: | ---: |
| Entry point read for a ROS 2 architecture prompt | 7/7 | 7/7 | 7/7 |
| No entry point read for exclusions | 3/3 | 3/3 | 3/3 |
| Expected diagram count | 10/10 | 10/10 | 10/10 |
| Expected output directory for ROS 2 diagrams | 7/7 | 7/7 | 7/7 |
| ROS 2 diagram validation with zero errors | 7/7 | 7/7 | 7/7 |
| Semantic legend tags available for validation | 7/7 | 5/7 | 7/7 |
| Architecture index present | 5/7 | 5/7 | 5/7 |
| Expected language on the software-only and TF pages | 0/2 | 0/2 | 2/2 |

The benchmark uses successful reads of the skill as observable activation. Wildcard reads whose output contained the skill frontmatter counted as reads. This sample found no activation gain from the description alone.

## Artifact review

Reviewed the rendered ROS 2 pages from all three runs in Draw.io Desktop 32.8.8. The simulation case used the requested output path and Spanish language throughout. The candidate selected a data-flow view for the simulation profile. It did not illustrate the full simulation execution boundary from the SIM template. The QoS candidate used dotted, undirected endpoint links and identified the endpoints as incompatible. The description-only diagram used a data-flow-like arrow with a legend explaining that delivery was blocked. The candidate consistently labeled static evidence as unobserved at runtime and presented the requirements-only case as proposed.

Each update kept the TF file byte-for-byte identical and retained the edited node's canonical ID and geometry. Two scoped cases omitted the index in all three stages. The targeted rerun below assesses the clarification that one-page and update requests also get an index unless the user explicitly excludes supporting files.

## Focused index retest

| Prompt | Original candidate | Clarified index rule | Explicit delivery check |
| --- | --- | --- | --- |
| Software-only / one editable view | Index absent | Index absent | Index present |
| Update existing view | Index absent | Index present | Index present |

Both cases in the final retest read the skill, produced the expected number of diagrams and passed XML validation. The update preserved the existing TF file. The focused retest only reran the two affected prompts. The full comparison used one session per case per variant, so the results do not estimate activation rates beyond these prompts.
