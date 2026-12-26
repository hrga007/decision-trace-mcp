# Compare component and service assurance

For a Nordic and Baltic reference model such as NOBCCS, obtain the exact published package first. Record issuer, version, status and scope for each requirements text, provisions document, annex and evaluation method. Treat alternative national drafts as independent baselines. Do not rank documents by filename alone.

Build a comparison at the component boundary. Use the actual component names and provision codes in the selected edition.

| Comparison row | Question for the scheme owner |
| --- | --- |
| Solution, provider and underlying component | Which object is assessed and which dependencies are inherited? |
| Assurance and evaluation | What claim is tested, by whom, against what version and method? |
| Certificate chain | What evidence can be reused and what remains for the whole solution? |
| Change and surveillance | Which actor classifies a change, requires reassessment and records a decision? |
| Vulnerability or suspension | Which relying certificates may be affected and who determines the consequence? |
| Maintenance | Who approves new requirements and how do existing certificates transition? |

For each difference, cite the source row and national counterpart. Give binding gaps a separate severity from optional design improvements. Record the impact, mitigation, owner and test for closure. A missing provision code stays unknown.

**Control.** If one component loses its assurance evidence, trace dependent claims. Report each affected dependency and the rule needed to decide suspension. Never infer automatic withdrawal of every certificate from the diagram.
