# Domain and actor routing

Draw the smallest chain of responsibility for the question. Assign the duty to the actor named by the source. One institution may perform several functions. Require separate evidence for each function.

| Domain | Starting distinction | Evidence that can resolve a disagreement |
| --- | --- | --- |
| Identity proofing and person identification data (PID) | Proofing evidence, PID issuance, activation, validity and revocation are distinct events. | Issuer policy, authoritative data, wallet-unit status, event time and the applicable clause |
| Wallet provider | Separate the solution, instance, unit and its attestations. | Versioned architecture, status event, assessed configuration and trust relationships |
| Attributes | Distinguish the authentic source, intermediary, issuer and relying party. Check whether a qualified, public-sector or other attestation is involved. | Applicable category, issuer mandate, disclosed attributes, purpose and evidence provenance |
| Relying party | Separate registration, intended use, requested attributes, access certificate, registration certificate and runtime behaviour. | Registration entry, authorisation, presented request, enforcement basis and notification timeline |
| Cross-border matching | Distinguish valid authentication from linking to an existing account. | Matching inputs, uniqueness, ambiguity, manual alternative, information given to the user and logs |
| Certification | Separate development, conformity assessment, accreditation and supervision. | Scheme, certificate scope, assessed release, change criteria and disposition |
| Trust services | Separate provider status, service status, qualification and a specific transaction. | Supervisory decision, service record, effective interval and supporting assessment |

## Generic national integration map

- **Authentication broker.** Examine login, session renewal, logout, error handling and assurance. A broker session alone does not establish a right to act for another person.
- **Authoritative register and exchange layer.** Trace requested field, authoritative source, legal basis, permitted purpose, responsible actor, data minimisation and freshness. A technical route supplies connectivity. Obtain separate evidence of access rights.
- **Cross-border evidence exchange.** Keep the requesting service, evidence provider, identity match, user interaction and evidence transfer distinct. A wallet presentation alone does not establish that evidence was delivered.
- **Mobile application.** Trace initiation, app hand-off, return, cancellation, timeout, accessibility and fallback. Separate notification delivery from official receipt or procedural effect.
- **Signing, sealing and status.** Identify the object, issuer, provider, intended assurance and applicable profile. Separate a transport credential from a signing or sealing credential. Escalate unverified qualification and certification claims.
- **Release.** Map test, pilot and production to separate owners, authorisations, environments and evidence. Obtain the release identifier and scope before reusing a test result.

## Workshop method

Collect the service owner's intended outcome, the architect's constraints, the operator's failure cases, the legal owner's authority and the assessor's evidence needs. Ask each participant what would falsify their interpretation. Finish with named roles, recorded decisions, unresolved alternatives, owners, deadlines and recheck triggers. Never infer agreement from silence.
