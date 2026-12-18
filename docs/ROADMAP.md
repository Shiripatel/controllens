# SaaS delivery roadmap

[BRD](BRD.md) · [Feature register](FEATURES.md) · [Target architecture](SAAS.md) · [Foundation UAT](FOUNDATION-UAT.md)

The v1.2–v1.4 commits added the control workspace, My Work and journal testing. Earlier roadmap labels conflicted with shipped work. Use these dependency stages going forward. All are proposed.

| Stage | Scope | Exit gate |
|---|---|---|
| A1 • Tenant foundation | F01–F05 | Two synthetic firms, explicit legacy mapping, verified isolation and suspension |
| A2 • Team and engagement | F06–F14 | Invite, assign, revoke and independently review within scope |
| A3 • Product experience | F15–F18, F31–F32 | Public tour, role home and plan enforcement. Pass T01–T10. |
| B • Pilot readiness | F19–F23 | Security review, recovery drill, retention agreement and operational sign-off before real evidence |
| C • Audit execution | F24–F28, F33–F34 | Reproduce the eight-grant example with evidence references and independent approval |
| D • Expansion | F29–F30 | Review portal isolation and billing reconciliation before rollout |

## First sprint • A1

1. Engineering records baseline CI results and inventories all ownership paths. QA creates two synthetic organizations.
2. Data engineering implements reversible migration and explicit legacy mapping. Stop if record counts or hashes differ.
3. Backend implements operator provisioning, owner invitation issuance, membership context and suspension. Use seeded memberships until invitation acceptance in A2.
4. QA runs T01 with seeded membership, T02 and T03 against available resources. Record missing worker checks as open until B. Repeat full scenarios with each dependent feature.

Later discovery includes configurable methods, management reporting, finance controls, ERP integrations and continuous monitoring. Revisit after pilot feedback.

## Historical plan

The following original targets are retained for reference. Their version numbers are obsolete.

## v1.0 (done)

- ITGC library: 20 controls across APD, PC, CO, PD
- DE, OE and Reviewer agents with step-by-step trace
- Citation checks, downgrade of unsupported claims, code-only math
- Sampling engine with seeded selection and override rules
- Preparer / reviewer sign-off, segregation of duties, automatic revocation
- Review notes, exceptions, CSV export
- Hash-chained audit trail, evidence hashing, roles, lockout
- Docker + Postgres, CI, offline demo mode

## v1.1 (done)

- Screenshots and scanned PDFs read by the AI as images
- Evidence intake check on every upload
- Citation viewer with the quote highlighted
- Evidence request list (per control and engagement, CSV export)
- Printable work paper export
- Model per kind of step, hourly run limit
- Alembic migrations, one-click Render deploy

## v1.2: production hardening

- [ ] SSO (OIDC: Azure AD, Okta) and MFA
- [ ] Job queue for agent runs (Arq / Celery / Azure Service Bus), more than one worker, retry on restart
- [ ] Evidence in Azure Blob / S3 with encryption and malware scan
- [ ] Secure cookies instead of browser storage, plus rate limiting
- [ ] Daily audit-chain anchor to write-once storage

## v1.3: better agents

- [ ] Evaluation set: gold-standard controls with known answers, re-run on every prompt change
- [ ] Prompt caching for large evidence sets
- [ ] Client portal: clients upload against requests with their own login

## v1.4: reporting

- [ ] Digitally signed PDF version of the work paper
- [ ] Deficiency summary and aggregation
- [ ] Engagement dashboard export for management

## v2: beyond ITGC

- [ ] Business process controls: P2P, O2C, R2R, payroll
- [ ] SOC 1 / SOC 2 control mapping
- [ ] Roll forward to the next period
- [ ] Continuous control monitoring on live data
- [ ] Multi-tenant (one firm, many clients) with data isolation and retention rules

## Agent execution increment

[RCM and agent supervision](MATRIX.md) is available for synthetic testing ahead of the tenant rollout. F31–F33 need validation under tenant scope. F34 remains planned.
