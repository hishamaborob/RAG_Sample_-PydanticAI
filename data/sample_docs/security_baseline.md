---
document_id: security-baseline-2026
collection_id: security-policies
title: Enterprise Security Baseline
allowed_roles: [employee, hr, finance, engineering]
status: active
version: 2026.1
---

# Enterprise Security Baseline

## Required controls

All managed devices must use disk encryption, screen lock after 10 minutes, and phishing-resistant
multi-factor authentication. Report suspected credential exposure to Security Operations within
one hour.

## Data handling

### Restricted information

HR records, financial close materials, and production secrets must remain in their role-restricted
collections. Access control is applied before retrieval; an answer must never reveal that a
restricted chunk was considered.
