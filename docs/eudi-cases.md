# EUDI Wallet decision review

Ten fictional cases built around selected public texts. The snapshot is 19 December 2026. A later date simulates application, assuming no further changes. For a live decision, confirm the applicable texts and local evidence.

Try `python eudi.py registration --date 2026-07-22` and repeat with 2026-08-11. The source set and the interpretation change together.

## 01 · When an earlier answer was right

| Date | State | Effect on delivery |
| --- | --- | --- |
| 21 Jul 2026 | Original wording | The earlier memo reflected the discretion in Article 8. Keep its original date and scope. |
| 22 Jul 2026 | Amendment published | The new wording is public. Reopen the launch checklist and identify the affected provider role. |
| 11 Aug 2026 | Change in force | The amended text requires authorisation. The underlying regulation has a separate application date. |
| 24 Dec 2026 | Application · simulation | Assuming no further changes, test the obligation for this date. Seek the national designation and operating evidence. |

### 01 · Registration certificates (registration)

**The original project memo treats registration certificates as optional. Can the team still use that assumption?**

_Member State, registrar and certificate providers_

- The architect points to the wording used when the project began.
- The regulatory specialist checks which version governs the planned launch.

**Planning for application on 24 December 2026.** The amended text now requires a Member State to authorise at least one registration certificate authority and provide for automated issuance without undue delay after registration. The base act applies from 24 December 2026.

**Next check.** Obtain the national designation and the provider’s implementation evidence. The EU text alone cannot identify the appointed organisation or prove the service is running.

- [2025/848 as adopted](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ%3AL_202500848#page=6), Arts. 7, 8(1), 11 (original regulation)
- [2026/1730](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32026R1730#page=2), Art. 1(4), Art. 2 (amending regulation)
- [2025/848 consolidated 11 Aug 2026](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A02025R0848-20260811#page=7), Arts. 7–9 and 11 (consolidated reading copy)

## 02 · Who can require a suspension?

### 02 · Over-requested attributes (excess)

**A service registers an age check but also requests a home address. Should its registration be cancelled automatically?**

_Wallet provider and registrar_

- The service desk wants to block every excessive request.
- The registrar distinguishes a user warning from a formal sanction.

**Planning for application on 24 December 2026.** Article 8(2)(c)–(d) addresses the permitted request and the user warning. Excessive requests can trigger the registrar’s discretionary route under Article 9(2)(c). Article 9(4) requires a proportionality assessment on this route.

**Next check.** Compare the actual request with the registered purpose and attributes. Document the warning and assessment. Check for any separate mandatory trigger.

- [2025/848 consolidated 11 Aug 2026](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A02025R0848-20260811#page=7), Arts. 7–9 and 11 (consolidated reading copy)

### 03 · Supervisory intervention (order)

**The supervisory body now requests suspension under the provision referenced in Article 9(1). Is this still discretionary?**

_Supervisory body, registrar and both certificate providers_

- Support assumes the same process applies to every incident.
- The case officer checks the requesting authority and exact action.

**Planning for application on 24 December 2026.** Article 9(1) makes the qualifying request binding on the registrar. Under paragraphs 5–6 the registrar must notify the affected party and relevant providers without undue delay, within 24 hours of the action. Providers handle applicable revocations without undue delay.

**Next check.** Verify the authority and request, then record the action, its time, notices, reasons, appeal information and certificate outcomes separately. Do not copy the notice deadline onto revocation.

- [2025/848 consolidated 11 Aug 2026](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A02025R0848-20260811#page=7), Arts. 7–9 and 11 (consolidated reading copy)

## 03 · Which object changed status?

### 04 · An identity card expires (card)

**The physical card used at enrolment expires today. Does Article 5 alone require automatic revocation of the wallet’s person identification data (PID)?**

_PID provider, source register and wallet provider_

- A support agent assumes the two lifecycles must coincide.
- An identity specialist asks whether the issuer’s published policy links the two events.

**Selected sources as of 19 December 2026.** Physical card expiry is not a standalone trigger listed in Article 5(4). The PID provider can define other circumstances in its published policy. The facts do not establish either automatic revocation or continued validity.

**Next check.** Check PID expiry, the issuer’s policy, applicable national rules and other revocation events. Keep expiry and revocation as separate states.

- [2024/2977 consolidated 11 Aug 2026](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A02024R2977-20260811#page=5), Art. 5(1)–(5), including the amendment by 2026/1731 (consolidated reading copy)

### 05 · An attestation is revoked (attestation)

**The attestation of the wallet unit that received the PID has been revoked. Does the earlier card-expiry analysis settle this case?**

_Wallet provider and PID provider_

- Operations proposes waiting for the physical card to expire.
- The issuer checks the event type and the binding to the affected wallet unit.

**Selected sources as of 19 December 2026.** Revocation of the relevant wallet unit attestation is a listed PID revocation trigger under Article 5(4)(b). The issuer controls the PID it issued. Article 5(3) sets a 24-hour notice period after revocation and paragraph 5 makes revocation irreversible.

**Next check.** Verify the unit link and status evidence. Record the PID action and user notice. Do not extend the conclusion to other units without evidence.

- [2024/2977 consolidated 11 Aug 2026](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A02024R2977-20260811#page=5), Art. 5(1)–(5), including the amendment by 2026/1731 (consolidated reading copy)

## 04 · Can we link this person to a record?

### 06 · Two possible identities (collision)

**A cross-border public service validates a wallet presentation. Two people still match after normalising spelling. Can the service select the higher score?**

_Public sector relying party, matching service and user_

- An engineer suggests selecting the closest record.
- An experienced caseworker asks whether the result uniquely identifies a person.

**Planning for application on 24 December 2026.** A valid presentation does not resolve a collision. Article 2(6)–(7) addresses spelling differences and treats multiple candidates or unresolved ambiguity as unsuccessful. Article 4 sets out the user-information and alternative routes.

**Next check.** Do not auto-link. Explain the outcome and available alternatives. Check whether a complementary process resolves the ambiguity. Never infer a new user from failure alone.

- [2025/846](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ%3AL_202500846#page=4), Arts. 1, 2(1)–(9), 3–6 (implementing regulation)

### 07 · One exact match (unique)

**The same service validates the required data and obtains one exact, unequivocal match to an existing record. What changes?**

_Relying party and matching operator_

- One team assumes that finding the record ends the process.
- A service owner checks what the user must be told.

**Planning for application on 24 December 2026.** An exact match to one person meets the stated branch of Article 2(7). Article 3 covers what follows, including information on the first successful match. Article 5 addresses logging obligations.

**Next check.** Test notice and logging separately from matching. Keep personal data out of this demonstration and check the retention purpose before choosing a period.

- [2025/846](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ%3AL_202500846#page=4), Arts. 1, 2(1)–(9), 3–6 (implementing regulation)

### 08 · National architecture choice (central)

**Does the cross-border matching rule force every Member State to build a single central matching service?**

_Member State, relying party and register operator_

- A programme lead prefers a single integration point.
- An architect documents alternatives and who is accountable in each.

**Planning for application on 24 December 2026.** Article 2(2) describes several actors that can perform matching. Article 2(8) permits a public-body-operated central system. The option does not establish a particular national architecture.

**Next check.** Ask for the national decision, the roles and the interface owner. Test the chosen route against the same unequivocal-match criterion.

- [2025/846](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ%3AL_202500846#page=4), Arts. 1, 2(1)–(9), 3–6 (implementing regulation)

## 05 · What did the tests actually establish?

### 09 · Certified wallet update (release)

**A provider is updating a certified wallet. Does every change trigger a full recertification?**

_Certificate holder and issuing certification body_

- A release manager treats a routine update as automatically covered.
- An assessor asks what changed in the certified scope and controls.

**Selected sources as of 19 December 2026.** Article 18(2) addresses recertification. Paragraphs 3–4 require the scheme to distinguish changes handled through special evaluation from checks on maintenance processes. Article 5(4) connects change notification to defined impact criteria.

**Next check.** Get the applicable scheme, certified baseline, change record and impact assessment. Check notification criteria and obtain the certification body’s determination.

- [2024/2981](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32024R2981#page=15), Arts. 5(4), 18(1)–(4) and Annex IX (implementing regulation)

### 10 · Technical tests and legal status (conformance)

**A team passes its selected ARF conformance tests after a release. Is that enough to assert that the changed wallet remains certified?**

_Test lead, scheme owner and certification body_

- The test lead can demonstrate functional behaviour.
- The certification lead checks whether those tests cover the assessed change and affected components.

**Selected sources as of 19 December 2026.** ARF v3.0.0 introduces a functional conformance assessment framework. Its test results can support an assessment. They cannot establish the scheme-specific disposition of a change under Article 18(3)–(4) of Regulation 2024/2981.

**Next check.** Link the technical test version, build and results to the certification baseline. Obtain the documented assessment outcome before making a certification claim.

- [EUDI Architecture and Reference Framework v3.0.0](https://github.com/eu-digital-identity-wallet/eudi-doc-architecture-and-reference-framework/releases/tag/v3.0.0), Release notes, sections 3.11.2 and 7.5 (technical release)
- [2024/2981](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32024R2981#page=15), Arts. 5(4), 18(1)–(4) and Annex IX (implementing regulation)
