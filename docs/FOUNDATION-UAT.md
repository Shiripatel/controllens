# Foundation acceptance tests

Status • Planned, unexecuted. Run against synthetic data on PostgreSQL. Use two firms North and South, one shared identity with different roles, one North-only user, two North clients and one South client. Give clients matching filenames and distinct marker values.

| Test | Features | Exercise and expected outcome |
|---|---|---|
| T01 | F01–F02 | Retry creation. Verify one firm and owner invitation. Accept and verify distinct memberships for the shared identity. |
| T02 | F03–F04 | Migrate a legacy copy. Unknown owners stop migration. Reconcile mapped records and hashes, then reuse a pooled connection across firms and verify no leakage. |
| T03 | F05 | Suspend North during a run. Existing sessions cannot read or deliver results. South remains available. Restore North and verify counts. |
| T04 | F06–F07 | Reject wrong-address, expired, revoked and reused invites. Refuse last-owner removal. Remove an auditor and retry a previously valid download. Expect denial. |
| T05 | F08 | Switch from North admin to South preparer and use Back. No North content or admin rights remain. |
| T06 | F09–F11 | Create client and engagement, reject inverted dates and foreign manager. Assign staff. Verify an unassigned admin cannot open evidence. Archive client and verify history. |
| T07 | F12 | Try another firm and an unassigned same-firm engagement across direct links, reports, search, files, journals, counts and exports. No marker or metadata disclosed. |
| T08 | F13–F14 | Prepare, change role and attempt self-approval. Verify denial, independent approval and scoped events with no secrets. |
| T09 | F15–F17 | Open tour signed out, then sign in and navigate by keyboard from My Work to assigned engagement. Verify empty and failure states. |
| T10 | F18 | Disable a feature and call its API directly. Expect denial. Restore entitlement and verify prior work remains. |

For every test record build SHA, environment, actor, expected and actual result, evidence link, defect and retest status. Block foundation release on any failed case. Passing these cases alone does not authorize live evidence.
