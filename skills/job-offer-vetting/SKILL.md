---
name: job-offer-vetting
description: Use when a job offer or recruiter email needs scam vetting.
version: 1.0.0
author: gentech
license: MIT
metadata:
  hermes:
    tags: [scam, jobs, phishing, verification, recruitment]
    related_skills: [measured-claim-check, external-answer-gate]
---

# Job-offer / recruiter-contact vetting

## When to Use
- A job offer, recruiter outreach, or hiring email arrives — especially remote/pay-sounding roles or roles the user did not pursue — and must be judged real or scam.
- The user asks "is this recruiter / HR email / job listing legit?" or reports a suspicious hiring contact.
- Not for verifying terms inside an accepted offer — that is measured-claim-check.

## Always-on rules
- Answer with a verdict + the checks that produced it, never a vibe. "Real listing" and "real sender" are DIFFERENT claims — state each separately.
- Never advise engaging the contact channels inside the suspect email (reply addresses, Telegram handles, WhatsApp numbers, links). Verify THROUGH the original listing's application route, not the email's addresses.
- The endgame rule stated to the user up front: a real employer never asks for a fee, deposit, funded "trading account", software install, or ID/KYC before a signed offer. Any one of those = confirmed scam, stop.

## Procedure
1. **Locate the canonical listing** (2+ independent job boards to confirm the posting is real). Read the FULL listing on one board, not a summary.
2. **Cross-read the company's own website from the listing's link.** Fetch it; check title/meta, what the company says it does, and whether a careers/hiring page openly exists. A site whose story doesn't match the listing's language (different business, dead or 403 careers page) outweighs the listing being real.
3. **Footprint the named recruiter/HR person and handles.** Search: name + role; exact Telegram/WhatsApp handle or phone (quoted and unquoted). A real HR head at a company that posts public ads leaves traces. Zero relevant hits across name, handle, AND phone is a strong scam signal.
4. **Sender-domain test (the 10-second decider).** Get the From: address. Real company domain → plausible, verify it's the domain the listing publishes; freemail (gmail/outlook/proton) or a lookalike → impersonation, verdict no.
5. **Pattern-match the email against the documented stage script** (FTC/IC3-tracked employment-scam playbook): unsolicited contact → enticing pay-for-effort → move off official channels onto chat apps → small tasks/training → the fee/deposit ask. Count how many stages the email already matches.
6. **Report the deliverable**: what is verified real (listing), what is verified fake/absent (sender), which stages matched, the one check that settles it, and the never-do list.

## Pitfalls
- Do not stop at "the listing is real." Scammers routinely cover real listings from real boards — the listing proves the JOB was advertised, nothing about who is emailing.
- Quote-placeholder artefacts in the body (company name rendered like a variable, e.g. stylised "COMPANY <NAME>", reused identically in body and signature) mean a mass-sent template — it cannot have been written for the recipient.
- An interview with no date, no interviewer, no role title, no reference to what the candidate applied for is not a scheduling oversight; a real next-stage email names the role.
- Salary band far below the candidate's demonstrated level is not flattery to weigh — it is a mismatch signal that a real firm at that level would want a live call instead.
- If the company website's domain reads like an unrelated industry and the site sells a community/course rather than performing the job's business, say so plainly — the mismatch is often louder than any single red flag.

## Deliverables
- If a reply is wanted: draft an EMAIL-ONLY message that asks for the company domain, a scheduled video call with the hiring manager, and the role in writing — commits to nothing, sends no documents. It must work in the good case too (a real recruiter answers it in one line).
- Offer (not auto-run) a standing note capturing the playbook + three core checks (sender domain, site-vs-listing match, video-with-named-human) as the reusable defence.
