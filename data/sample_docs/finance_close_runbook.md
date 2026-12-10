---
document_id: finance-close-runbook-2026
collection_id: finance-runbooks
title: Month-End Close Runbook
allowed_roles: [finance]
status: active
version: 2026.1
---

# Month-End Close Runbook

## Controls

Only Finance users may access the close workbook, reconciliation attachments, or exception
queue. The controlling policy is **POL-FIN-409**: no journal may be posted without preparer and
approver separation.

## Runbook steps

1. Freeze subledger imports at 18:00 UTC on the final business day.
2. Reconcile cash, revenue, and accrued expense accounts.
3. Route exceptions over USD 10,000 to the Controller.
4. Publish the signed close checklist to the Finance collection.

### Error reference

`FIN-CLOSE-409` means an approver attempted to approve their own journal. Reverse the draft
journal and assign a separate approver.
