# ControlLens SaaS business requirements

Draft 0.2 • 18 December 2026 • Product owner review pending

[Delivery plan](ROADMAP.md) · [Feature register](FEATURES.md) · [Target architecture](SAAS.md) · [Acceptance scenarios](FOUNDATION-UAT.md)

## Business outcome

An internal audit department or audit firm can onboard its own team, segregate client engagements and control access without asking engineering to change the database. The first demonstration ends when an assigned preparer opens an engagement and a removed member loses access. Use synthetic data until the pilot gates pass.

The paying organization is the tenant. An audit firm may serve several clients inside one tenant. An internal department can use its own legal entity as the client. An engagement represents a scoped audit for a period. Membership in one organization conveys no rights in another, even for the same identity.

## Actors and decisions

| Actor | Permitted responsibility | Limit |
|---|---|---|
| Service operator | Provision, suspend and restore organizations | No routine access to audit content |
| Owner | Manage organization, admins and ownership transfer | Cannot remove last active owner |
| Organization admin | Invite and remove members, manage clients and assign engagement managers | No automatic evidence access |
| Engagement manager | Set scope and assign active members within assigned engagements | Cannot assign across organizations |
| Preparer | Work on assigned controls and submit conclusions | Cannot review own submission |
| Reviewer | Inspect assigned evidence, return or approve another person's work | Cannot approve as the preparer even after a role change |
| External respondent, later | Answer assigned requests | No internal workpapers or other client requests |

## Business requirements

| ID | Required outcome | Measure for acceptance |
|---|---|---|
| BR-01 | Provision and suspend an organization independently | Repeated provisioning produces one organization. Suspension blocks access while preserving history. |
| BR-02 | Maintain one identity with isolated memberships | Switching organizations clears prior workspace state. Removed members lose access on their next request. |
| BR-03 | Limit data to authorized organization and engagement | Zero unauthorized results in the defined isolation suite, including files, counts and exports |
| BR-04 | Set up an audit without engineering help | Owner can invite a manager who creates a scoped engagement and assigns a preparer through the UI |
| BR-05 | Separate the public product tour from customer work | Anonymous visitors see synthetic examples only. Staff see their active organization and assigned work. |
| BR-06 | Preserve accountability and independent review | Every tested privileged change records actor, organization, action, outcome and time. Self-review is denied. |
| BR-07 | Operate a recoverable service | Demonstrate restore, access revocation, protected file handling and failed job recovery before live evidence |
| BR-08 | Enforce commercial access consistently | Server enforces enabled features and limits. Plan changes preserve prior work. |
| BR-09 | Make assisted testing reproducible | Each conclusion links to versioned inputs, procedures and human decisions. Missing support stays unresolved. |
| BR-10 | Supervise agent execution from the RCM | Show eligibility by control, authorize a specific agent run and report every submission or rejection. Only humans conclude and sign. |
| BR-11 | Distinguish workflow progress from test outcomes | A successful agent run may coexist with insufficient evidence or an ineffective conclusion. Counts reconcile to accessible controls. |

## Operating model

An auditor selects scoped controls and an agent. The platform checks prerequisites, presents blocked items and submits only eligible tests after confirmation. The auditor inspects evidence and draft results, resolves gaps and records a conclusion. A separate authorized reviewer signs off. A file count alone cannot establish evidence sufficiency. See [matrix operating notes](MATRIX.md).

## Pilot decisions and boundaries

Proposed defaults are invitation-only onboarding, manual plan assignment and one organization per initial customer deployment. Model tenants from day one and test two organizations together in staging. Shared hosting requires a separate isolation review. No public signup, card collection, ERP connectivity or new autonomous testing in the foundation milestone.

Before accepting real evidence, the product owner must agree retention, export and closure terms with the pilot customer. Engineering and security must agree hosting region, recovery targets, identity provider and approved AI data flows. Until then keep external model processing off for customer data.

Success measures for the synthetic pilot are all foundation scenarios passing, zero cross-scope disclosures, and one complete onboarding without database edits. Record time to first engagement and onboarding errors before setting commercial targets.
