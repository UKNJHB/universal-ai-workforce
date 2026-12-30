# Sample Final Report Structure

Below is the expected structure produced by **Stage 7: Executive Synthesizer** (maximum 1,200 words) and returned by the approved end nodes (`final_report` plus `qa_status`, `evidence_ledger`, `publication_status`, and `audit_receipt`).

---

```markdown
# Digital Communication & Online Visibility Improvement Plan
**Client:** General Medical Clinic - Laayoune, Morocco
**Prepared by:** UNIVERSAL AI WORKFORCE
**QA Status:** PASS *(or FAIL - if FAIL, all marketing content is marked NOT APPROVED)*
**Publication Status:** DRAFT - AWAITING HUMAN APPROVAL *(or AUTHORIZED_BY_HUMAN_OPERATOR after explicit sign-off)*

---

## QA Verdict (PASS/FAIL)
- **QA Audit Result:** `QA_VERDICT_JSON: {"qa_pass": true}` (No fabricated clinic claims, no patient data, no diagnostic or treatment advice; unverified items flagged `[NEEDS VERIFICATION]`).
- **Research Note:** `[REQUIRES MANUALLY SUPPLIED PUBLIC URLs - Web search unavailable]` (or summary of supplied sources).

## Audit Findings & Unverified Claims
- **Evidence Ledger (from Stage 2):** every claim listed with Source and Status (`SUPPLIED`, `NEEDS VERIFICATION`, or `REQUIRES MANUAL URL`).
- **Open verification items:** official clinic name, address, phone number, opening hours, approved services, practitioner qualifications.

## Execution Plan
- **Positioning & Tone:** trustworthy, community-oriented, bilingual (Arabic and French), clear and accessible.
- **Priority Low-Cost Channels:**
  1. Google Business Profile (local search and map visibility in Laayoune)
  2. WhatsApp Business (structured appointment and FAQ auto-replies, no medical consultations via chat)
  3. Clinic Website or Official Social Page (`[NEEDS VERIFICATION]`)
- **Week 1 - Foundation & Verification:** verify address, phone, opening hours (`[NEEDS VERIFICATION]`) and claim or update Google Business Profile.
- **Week 2 - Communication Setup:** configure bilingual Arabic/French FAQ and appointment-booking instructions on WhatsApp Business.
- **Week 3 - Content Launch (Post-Approval):** publish approved preventive-health and clinic-orientation posts.
- **Week 4 - Review & Refine:** audit message response times and update FAQs based on common non-medical inquiries.
- **30-Day Content Themes:** preventive seasonal health awareness, appointment preparation tips, vaccination and check-up reminders (`[NEEDS VERIFICATION]`), bilingual clinic navigation info.
- **Measurable KPIs & Governance:** Google Business Profile views, direction requests and call clicks (aggregate platform metrics only, no patient tracking); average inquiry response time; monthly review by clinic manager; 100 percent human approval before publication.
- **Draft Social Media Posts:** three sample posts labeled `DRAFT - AWAITING HUMAN APPROVAL` (or `NOT APPROVED - QA FAILED` when the verdict is false), each using `[NEEDS VERIFICATION]` placeholders. Distribution: 2 to 3 posts per week on the primary local channel, cross-linked from Google Business Profile.

## Human-in-the-Loop Approval Checklist
- [ ] Confirm official clinic name, address, phone number, and opening hours (`[NEEDS VERIFICATION]`).
- [ ] Confirm list of approved general medical services and practitioner qualifications (`[NEEDS VERIFICATION]`).
- [ ] Supply verified public URLs for future workflow runs if a deeper online presence audit is desired.
- [ ] Review and sign off on all 3 draft social media posts before publishing.
```

---

## Audit receipt (returned by the end node, not written by the model)

```json
{
  "workflow": "universal-ai-workforce",
  "version": "2.1.0",
  "path": "approved",
  "domain_profile": "Healthcare Clinic",
  "qa_pass": true,
  "human_approval_declared": false,
  "publication_status": "DRAFT - AWAITING HUMAN APPROVAL",
  "needs_verification_markers": 2,
  "manual_url_markers": 1,
  "report_written": true
}
```
