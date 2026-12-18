# Control testing and agent supervision

## Auditor workflow

1. Open Dashboard. The agent queues count distinct controls in all accessible active engagements. They are independent of the progress chart filters and can overlap. Failed runs means the latest run for at least one agent failed.
2. Open Controls or the matrix in an engagement. Search, sort, filter, wrap text and choose columns. Export CSV includes all filtered rows and visible data columns. Selection only affects agent execution.
3. Select rows and choose Run AI testing. Pick design, operating effectiveness or reviewer. Inspect each blocker. Confirm to submit eligible rows. Keep the tab open until submission finishes.
4. Open the control reference to inspect run history, evidence and sign-offs. Confirm or challenge the agent draft. A completed job is not an audit opinion.

## Decision rules

| Dimension | Current interpretation |
|---|---|
| Evidence | Counts of files and outstanding requests. Supporting material excludes population files. Completeness requires judgment. |
| Execution | Latest recorded run per agent. Any active agent blocks another matrix submission for that control. |
| Conclusion | Separate design, implementation and operating results. Blank indicates no recorded result. |
| Approval | Current stage and non-revoked sign-offs. Matrix testing excludes already signed stages. An AI reviewer cannot sign. |

Operating tests require reviewed design and an active sample unless the methodology specifies a test of one. Reviewer runs require a successful latest design or operating run. The direct workpaper runner retains its existing workflow. These preflight rules apply to matrix submissions.

## Acceptance example

With the seeded offline demo, select 20 controls for design testing. Only the supported control should submit. Other rows explain missing support. Reopen the workpaper and verify the run, check the agent history and confirm that human approval has not changed. Verify an operating request without design review stays blocked.

The browser submits separate requests. Closing the tab can interrupt submission. Some rows may fail due to limits or permissions. Inspect history before resubmitting. Dashboard and matrix refresh periodically while visible. Durable retries, pausing, cancellation and signed plan snapshots remain planned.
