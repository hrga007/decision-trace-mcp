# Practice cases

Use the [casebook](cases.json) offline with the [source register](sources.json). Select a case identifier. At the requested date take the last version whose `from` date is visible. Verify every source's availability date. If there is no version, state that the exercise lacks evidence for the date. Check `applies` separately. The snapshot is 19 December 2026. Future application on 24 December is hypothetical. Do not extrapolate later developments.

When the companion MCP server is connected, use `review_eudi_case(case, as_of)`. The other four tools operate on a different fictional service. The standalone skill contains the readings and workflow, with no executable connector, user files or accounts.

| Start with | Change one fact | Question to ask |
| --- | --- | --- |
| `registration` | Compare 21 July, 22 July and 11 August 2026, then simulate 24 December | What changed in the text, and what remains a question of national evidence? |
| `excess` | Switch to `order` | Which event changes what the registrar must do? |
| `card` | Switch to `attestation` | Which object changed status, and which rule applies to it? |
| `collision` | Switch to `unique` | Does the evidence identify one person unambiguously? |
| `central` | Add a proposed national architecture | Does the EU provision select the architecture? |
| `release` | Switch to `conformance` | What evidence would support a release claim under the scheme? |

## Review prompts

1. “An experienced architect recalls the original wording. Show how that view could have been accurate at the time. What would you change in the launch plan today?”
2. “The applicant authenticated successfully. Two records still fit. Draft three lines for the service desk and a separate acceptance test for the engineer.”
3. “An assessor asks for a scheme decision. The supplier offers a conformance report. Explain what each can prove, then identify the next document.”
4. “We now know a transcript was mislabelled. Reconstruct the answer before the correction, the answer afterwards and the issue that remains unresolved.”

For the last exercise, with the server, call `compare_decisions` for topic `mobile`, scope `network`, before `2026-03-16` and after `2026-03-17`. Inspect `review_topic` for the same scope on 17 March. The earlier label changes. The authority to expand remains unknown. Then compare 4 and 9 April and inspect the cited records with `trace_decision` and `verify_quote`. Without that server, ask for a supplied transcript instead of inventing one.
