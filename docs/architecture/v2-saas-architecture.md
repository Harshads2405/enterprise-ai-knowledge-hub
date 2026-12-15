# V2 SaaS Architecture

## Product boundary

The platform is multi-tenant. An organization owns its users, documents,
conversations, workflows, notifications, and audit records. Every request is
resolved in the context of one organization before business logic runs.

```text
Platform
└── Organization
    ├── Members and roles
    ├── Approved knowledge documents
    ├── Conversations and messages
    ├── Employee workflows
    ├── Notifications and email events
    └── Audit events
```

No product service may accept an organization identifier from the browser as
the authority for access. The organization must come from the authenticated
membership context.

## Domain boundaries

```text
backend/app/
├── api/                    # HTTP transport only
├── core/                   # settings, auth context, shared policies
├── db/                     # engine, sessions, migrations integration
├── domains/
│   ├── organizations/      # tenants, memberships, invitations, roles
│   ├── documents/          # upload, approval, versioning, ingestion state
│   ├── conversations/      # chat history and message lifecycle
│   ├── knowledge/          # retrieval, citations, answer grounding
│   ├── workflows/          # actions, approvals, idempotency, execution
│   └── notifications/      # email and in-product notifications
├── infrastructure/
│   ├── llm/                # providers and model adapters
│   ├── embeddings/         # embedding providers and model lifecycle
│   ├── storage/            # object storage adapters
│   ├── email/              # email provider adapters
│   └── workers/            # queue and background jobs
└── main.py
```

The migration is incremental. Existing imports remain valid until a domain is
fully migrated and covered by tests. Do not create compatibility wrappers for
every file; use them only at a public boundary that must remain stable.

## Roles and permissions

| Role | Documents | Users | Workflows | Conversations |
| --- | --- | --- | --- | --- |
| Platform admin | Platform scope | Platform scope | Platform scope | Restricted by policy |
| Organization owner | Manage | Manage | Configure | Full organization scope |
| Knowledge manager | Manage | None | None | Read organization scope |
| Manager | Read approved | None | Approve assigned requests | Own scope |
| Employee | Read approved | None | Submit permitted actions | Own scope |

Permissions are checked in the domain service, not only in the route handler.

## Core data model

The first V2 migrations should introduce:

```text
organizations
organization_members
roles
permissions
organization_invitations
audit_events
```

Future workflow tables include:

```text
leave_balances
leave_requests
approval_steps
action_executions
notification_events
```

Every tenant-owned table must contain `organization_id` and have indexes that
begin with that column. Repository queries must require an organization context.

## Action safety

An AI action follows this lifecycle:

```text
Interpret request
    → collect missing information
    → validate policy and permissions
    → show action preview
    → require explicit confirmation
    → execute idempotently
    → emit notification
    → write audit event
```

The model may propose an action, but it may not silently execute an external
side effect such as sending email, submitting leave, or changing records.

## First vertical slice

V2 begins with organization membership, not an immediate rewrite of RAG:

1. Add organization membership and role concepts.
2. Resolve authenticated user context as `(user, organization, role)`.
3. Move document permissions to domain-level authorization.
4. Preserve the existing RAG behavior behind the new knowledge boundary.
5. Add an employee leave-request workflow with confirmation and audit events.

## Migration rules

- Every V2 phase receives its own Git checkpoint.
- Existing tests must pass before and after each migration.
- No database table is removed until a replacement migration is verified.
- No organization filter is accepted as an authorization claim from clients.
- Background jobs must be idempotent and retryable.
- External side effects require an audit event and an execution identity.
