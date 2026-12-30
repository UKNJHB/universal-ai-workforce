# Sample Input - Laayoune General Medical Clinic

Use the values below when testing the workflow in Dify's Run / Preview panel or with `scripts/run_workflow.py`. The workflow is domain-agnostic; this clinic scenario works by selecting the Healthcare Clinic domain profile.

---

## 1. `project_goal` (Required)

```text
Develop a practical, low-cost digital communication and online visibility improvement plan for a general medical clinic in Laayoune, Morocco. The plan must improve how local patients find accurate clinic contact/appointment information, strengthen patient trust through ethical health communication, and provide a 30-day draft content plan awaiting clinic management approval.
```

---

## 2. `project_context` (Optional)

Note on web search: this workflow runs without live web search. Paste verified facts into `verified_sources` instead. If left empty, Stage 2 will mark research as `[REQUIRES MANUALLY SUPPLIED PUBLIC URLs - Web search unavailable]` and tag unverified details as `[NEEDS VERIFICATION]`.

### Example A - Minimal Context (No URLs supplied)

```text
Location: Laayoune, Morocco.
Organization Type: General medical clinic (primary care / family medicine).
Languages: Arabic and French (local patients may also speak Hassaniya/Darija).
Budget Constraint: Zero or minimal monthly software spend; rely on free/low-cost tools.
Verified Public URLs: None supplied yet.
```

### Example B - With Manually Supplied Public URLs (Optional)

```text
Location: Laayoune, Morocco.
Organization Type: General medical clinic.
Languages: Arabic and French.
Verified Public URLs:
- Google Business Profile: [Insert verified Google Maps URL]
- Official Website: [Insert verified clinic URL or "None"]
- Facebook Page: [Insert verified Facebook URL or "None"]
Verified Opening Hours / Services: [Insert only verified details; leave blank if unverified]
```

---

## 3. `verified_sources` (Optional, Verified Sources Pack)

```text
Verified facts supplied by clinic management on 2026-01-15:
- Official name: Clinique Al Amal (general medicine)
- Phone: +212 5XX-XXXXXX
- Address: Avenue Hassan II, Laayoune
- Opening hours: Monday to Friday 08:30-18:00, Saturday 09:00-13:00
- Services: general consultations, vaccination, basic lab tests
Anything not listed above must stay marked NEEDS VERIFICATION.
```

---

## 4. `domain_profile` (Optional, default General)

```text
Healthcare Clinic
```

The profile applies deterministic sector guardrails: no diagnoses or prescriptions, no patient data, no fabricated services or prices, clinical management sign-off required.

---

## 5. `domain_constraints` (Optional)

```text
No WhatsApp medical consultations; appointment requests only.
```

---

## 6. `human_approval` (Optional, default PENDING - DRAFT ONLY)

Keep `PENDING - DRAFT ONLY` until a human operator has reviewed the generated draft. Set `APPROVED BY HUMAN OPERATOR` only after sign-off; the workflow then exits at `END: APPROVED DELIVERABLE` instead of `END: DRAFT - AWAITING HUMAN APPROVAL`.

---

## 7. `ai_engine` (Optional, Informational)

Leave at `Primary Engine (Default)`. The actual model binding is changed with `scripts/switch_model.py` or in the Dify model provider settings.
