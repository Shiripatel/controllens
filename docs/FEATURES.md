# SaaS feature register

[Business requirements](BRD.md) · [Milestones](ROADMAP.md) · [UAT](FOUNDATION-UAT.md)

All rows are planned acceptance targets. Existing functionality must be retested under organization scope. A1–A3 are the foundation priority. B blocks live customer evidence. C and D follow the foundation.

| ID | Stage | Requirement | Feature | Acceptance condition |
|---|---|---|---|---|
| F01 | A1 | BR-01 | Provision organization | Operator creates one organization and owner invite per request key |
| F02 | A1 | BR-02 | Identity and membership | One identity holds distinct roles in two organizations |
| F03 | A1 | BR-03 | Tenant context | Server verifies active membership on every request and rejects mismatched resource ownership |
| F04 | A1 | BR-03 | Legacy migration | Map existing records to an explicitly designated organization and reconcile totals |
| F05 | A1 | BR-01 | Suspend and restore | Block existing sessions and queued work while suspended, restore without duplicate records |
| F06 | A2 | BR-02 | Invitations | Accept once with matching verified identity, reject expired and revoked links |
| F07 | A2 | BR-02 | Member lifecycle | Remove access immediately and protect the last owner |
| F08 | A2 | BR-02 | Organization switcher | Clear cached queries, local selections and open documents when switching |
| F09 | A2 | BR-04 | Client register | Admin creates and archives a client without deleting engagement history |
| F10 | A2 | BR-04 | Engagement setup | Require client, period, scope and active manager, reject inverted dates |
| F11 | A2 | BR-03 | Engagement access | Manager assigns preparer and reviewer, deny unassigned users and admins without assignments |
| F12 | A2 | BR-03 | Scoped resources | Filter dashboard counts, search, journals, exports and evidence downloads |
| F13 | A2 | BR-06 | Audit history | Log privileged actions and denied access without tokens or evidence content |
| F14 | A2 | BR-06 | Independent sign-off | Reject self-approval even after reassignment |
| F15 | A3 | BR-05 | Public entry | Show synthetic tour and sign-in on separate public routes |
| F16 | A3 | BR-05 | Workspace shell | Show organization, engagement context, navigation and accessible empty or error states |
| F17 | A3 | BR-05 | My Work | Open assigned work from filtered counts and explain empty queues |
| F18 | A3 | BR-08 | Manual plan | Server checks feature flags and quotas even for direct API requests |
| F19 | B | BR-07 | Identity hardening | Validate enterprise SSO, MFA policy, session expiry and revocation |
| F20 | B | BR-07 | Evidence protection | Quarantine uploads, scan, encrypt and authorize each retrieval |
| F21 | B | BR-07 | Durable execution | Resume interrupted jobs once and recheck permissions before delivery |
| F22 | B | BR-07 | Recovery and retention | Restore an isolated backup, verify totals and demonstrate policy-based offboarding |
| F23 | B | BR-07 | Operations | Monitor errors and queue delays, exercise incident response and rollback |
| F24 | C | BR-09 | Methodology catalog | Version and validate the initial 20 controls before expanding to 50 |
| F25 | C | BR-09 | Audit orchestrator | Require human plan approval and retain step history |
| F26 | C | BR-09 | Evidence mapping | Link attributes to exact evidence locations and flag missing support |
| F27 | C | BR-09 | Testing and review | Reproduce six supported grants, one late approval and one missing ticket |
| F28 | C | BR-09 | Workpaper and issues | Export source references, decisions and open findings, block premature closure |
| F29 | D | BR-03 | Client portal | Restrict respondent access to assigned requests |
| F30 | D | BR-08 | Subscription lifecycle | Reconcile duplicate billing events and preserve data on downgrade |
| F31 | A3 | BR-11 | Shared RCM | Filter and sort portfolio and engagement rows, freeze references and export the visible columns |
| F32 | A3 | BR-11 | Agent queues | Open running, failed, exception, review and evidence queues from the shared dashboard |
| F33 | C | BR-10 | Bulk testing | Preview blockers, confirm an agent, check eligibility server-side and report individual outcomes |
| F34 | C | BR-10 | Durable orchestration | Store the approved plan and evidence snapshot, support recovery and prevent duplicate execution on retry |

Use the feature ID in issues, pull requests and test names. A feature closes after automated checks, UI review where applicable and recorded acceptance evidence.
