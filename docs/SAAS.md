# SaaS target architecture

Proposed design • [Current system notes](ARCHITECTURE.md) · [Business rules](BRD.md)

Retain the React client and modular FastAPI application. Introduce a single authorization boundary before adding agent capabilities. The diagram describes the target deployment.

```mermaid
flowchart TD
  Public["Public tour"] --> Demo["Synthetic fixtures"]
  Staff["Staff workspace"] --> Gate["Identity and organization checks"]
  Gate --> API["FastAPI domain services"]
  API --> DB["PostgreSQL"]
  API --> Files["Private evidence store"]
  API --> Queue["Durable queue"]
  Queue --> Worker["Scoped worker"]
  Worker --> API
  Worker --> AI["Approved model gateway"]
```

## Ownership model

| Record | Scope and invariant |
|---|---|
| User | Global verified identity. No global audit role inherited by tenants. |
| Organization | Immutable ID, lifecycle state and plan. A display name or email domain never grants access. |
| Membership | Unique organization and user pair with role and status. Invitations bind address, organization, expiry and a single-use token hash. |
| Client | Owned by one organization. Archive preserves history. |
| Engagement | Belongs to a client in the same organization. Include organization in parent keys to reject mismatched references. |
| Engagement member | References an active membership and an engagement in that organization. Store assignment separately from the organization role. |
| Audit records | Controls, requests, evidence, samples, journals, runs, notes and approvals inherit engagement scope. Verify full ownership chain on lookup. |
| Events and usage | Record organization, actor, resource, action, time and correlation ID. Restrict visibility and keep service events separate. |

## Request and execution rules

1. Authenticate the identity. Resolve selected organization from a validated session and check current organization and membership status. Treat IDs from the client as untrusted selectors.
2. Check entitlement, action and engagement assignment before fetching content. Enforce scoped queries for lists, search, dashboard totals and exports. Return a consistent unavailable response for unrelated objects.
3. Use database constraints and PostgreSQL row policies as additional isolation. Set transaction-local scope and test pooled connections with the application role. Deny missing scope.
4. Keep storage private. Authorize downloads through the API, partition cache keys and clear browser state on switch. Partition search and retrieval indexes by organization and engagement.
5. Persist job scope, initiating actor, input versions and idempotency key. Revalidate at start and before release of results. Stop revoked work and never send raw evidence to telemetry.
6. Record privileged changes with the transaction. Keep denied attempts independently. Review chain integrity per organization and preserve legacy history.

## Migration and rollback

Take a verified backup. Inventory tables, file references and audit chain. Create organization and membership tables, then stage nullable ownership keys. Require operator-confirmed mapping of the legacy deployment. Stop on unknown ownership. Preserve existing signed records and event hashes. Reconcile counts, foreign keys, file hashes and sign-offs. Enforce mandatory ownership and scoped constraints before enabling writes. Test a second synthetic tenant on PostgreSQL. On failure keep writes paused and restore the verified snapshot before reopening. Never return multi-organization data to an unscoped application.

## Current matrix integration

The [matrix](MATRIX.md) uses the existing engagement authorization and per-control run API. The dashboard and portfolio receive the same control rows for active engagements. The engagement matrix uses its authorized engagement list. Both use the same server-side function to compute prerequisites. The server rechecks matrix submissions before starting each background job. This does not yet provide tenant lifecycle management, durable batch recovery or plan versioning. Move coordination to the scoped worker architecture above before relying on unattended batches.
