# Learning with human review

## Choose the right destination

- Reusable method → proposed instruction change with target and control tests.
- Supported project claim → scoped memory with a source and validity period.
- Long document or new edition → versioned collection and a reference to the relevant passage.
- Unsettled issue → open question with an owner, evidence needed and review trigger.
- One-off editorial preference → local draft context unless a broader preference is explicitly confirmed.

## Connected storage

Search before saving. Compare the actor, object, date, jurisdiction, scope and supporting evidence of the nearest match. Reuse an existing entry when the claim is unchanged. Record a meaningful addition or correction once.

Use `remember` for one item of kind `fact`, `rule`, `legal_source` or `open_question`. Include a precise citation for a legal source. Keep a proposal's status in the claim. “The technical lead proposed X” is a fact about a proposal. It cannot be shortened to “X is required”.

For a direct user correction to a fact or rule retain `origin=user_correction`. A colleague's comment is expert input until verified. A correction does not change external legislation. For activity scope supply the activity. Reserve global scope for genuinely universal operating rules. Reconcile every reported potential conflict before relying on the new item. Preserve historical versions. Where the evidence cannot settle the disagreement, retain the conflicting claims and an open question.

Check review dates, validity and missing evidence separately. A due date signals a review. It does not automatically invalidate an otherwise supported fact. Do not retain passwords, tokens, private keys, identity attributes or entire messages.

## Turn a lesson into a measurable change

1. State the failure in the user's terms. Identify the smallest reproducible input, observed answer and expected answer with evidence.
2. Choose one behaviour to change. Predeclare target and control cases. Freeze the available sources, dates, model settings and evaluator. Keep a separate holdout for future validation.
3. Measure before and after on the same cases. Record count, direction, exact evidence, failures and plausible side effects. Include abstentions, false permissions and unnecessary escalation.
4. Record the evaluation and link the lesson. Submit a targeted proposal. Inspect the diff, base hash, previous version and unresolved writes. Do not treat favourable test results as authority to deploy.
5. Apply only after explicit human approval for the precise change. Stop if the hash changed. Verify the resulting version, repeat controls and retain a recovery plan. Do not auto-retry a partial write.
6. Close or defer each lesson with a reason. If a correction changes a one-off interpretation, end after the evidence update. Leave the instructions alone.

## Example evaluation design

A reviewer observes that an assistant treats every credential expiry as the same event. The target is to request issuer policy for physical card expiry. The control is to retain the separate trigger when the relevant wallet unit attestation was revoked. A third case with an unknown relationship between the unit and the issued PID must ask for that link. Score actor, trigger, source and next action separately. These are proposed tests for a live assistant. The included casebook checks predefined outputs only.

The system can reuse reviewed evidence and propose improvements. It does not train its own model or approve changes to itself.
