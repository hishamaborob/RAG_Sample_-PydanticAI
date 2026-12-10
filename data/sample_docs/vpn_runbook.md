---
document_id: engineering-vpn-runbook-2026
collection_id: engineering-runbooks
title: Corporate VPN Incident Runbook
allowed_roles: [engineering]
status: active
version: 2026.2
---

# Corporate VPN Incident Runbook

## ERR-VPN-712: certificate chain rejected

`ERR-VPN-712` indicates that the client cannot validate the internal certificate chain. Verify
that device time is accurate, renew the device certificate from Endpoint Manager, then retry the
connection. Do not distribute certificate files through chat.

## Escalation

If more than 5% of managed devices fail for ten minutes, page `NET-ONCALL` and create an
incident in the Engineering Operations collection.
