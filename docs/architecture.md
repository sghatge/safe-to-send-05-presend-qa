# Campaign QA Assistant — Architecture

## Purpose
Provide a transparent, deterministic pre-send validation layer for synthetic or approved test campaign metadata. The UI is a presentation layer over the existing Python rules engine.

## Component flow

```mermaid
flowchart TD
  A[User selects synthetic or test scenario] --> B[Streamlit interface]
  B --> C[Input normalization]
  C --> D[presend_qa.py deterministic rules]
  D --> E[Blocking checks]
  D --> F[Warning checks]
  E --> G[PASS or BLOCK verdict]
  F --> G
  G --> H[Human review and approved SOP]
  G --> I[JSON and CSV evidence export]
  H -. authorized process only .-> J[Campaign platform outside this prototype]
```

## Existing rule set
- Unsubscribe link — blocking
- Market legal footer — blocking
- Price/currency locale — blocking
- Marketing consent filter — blocking
- Proof sign-off — blocking
- Local quiet hours — blocking
- Marketing typology — blocking
- Seed list — blocking
- Subject length — warning

## Decision semantics
- **BLOCK:** at least one configured blocking rule failed.
- **PASS:** no configured blocking rule failed. Warnings may still exist.
- **PASS is not send authorization.** Human approvals, market-specific controls, and change governance remain mandatory.

## Data and security
- Examples are synthetic.
- No ACC API, database, SFTP, identity provider or activation endpoint is connected.
- Do not place credentials, recipient-level data, client extracts, internal URLs or confidential assets in the public demo.
- Any enterprise integration requires security/privacy review, approved architecture, access controls, audit logging, change management and formal ownership.

## Extension points
1. Versioned market rule profiles with explicit owners and effective dates.
2. Schema validation for imported test payloads.
3. Evidence/audit chain with immutable assessment IDs.
4. Human approval workflow with reviewer identity and timestamp.
5. Workflow diagnostics and SQL assistance as separate modules, not hidden inside the send gate.
