# Identity platforms and evidence exchange

Identify the failing transaction before requesting a log. Capture a synthetic correlation ID, environment, event time, interface version and expected outcome. Keep secrets, live identity attributes and authentication artefacts out of examples.

| Boundary | Check first | Example acceptance test |
| --- | --- | --- |
| Mobile app to wallet | Which app initiates the handoff, target, transaction state and return route | Cancel the handoff and verify that no success is recorded |
| Authentication broker to service | Issuer, audience, session boundary, assurance and logout propagation | A completed logout cannot silently resume the same protected session |
| Source register to PID issuer | Authoritative attribute, update event, freshness, mapping and policy | A stale record produces a visible review state |
| Relying party to register | Declared purpose, requested attributes and relevant certificate | An excessive request is flagged separately from registration |
| Cross-border evidence exchange | Requester, evidence provider, matching step and delivery receipt | An ambiguous match reaches the approved exception path |
| Notification service | Audience, payload minimisation, retry policy and deduplication | Repeated delivery preserves a single visible event |

For a Croatian deployment, identify the actual roles of the mobile service, identity broker and once-only exchange platform from authorised documentation. Avoid assuming that a working login establishes an exchange mandate. Separate test, pilot and production throughout the trace.

Report the first boundary at which observed behaviour diverged from the contract. Give the shortest reproducible test and state which side can confirm it.
