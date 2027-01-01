---
name: pg-recovery
description: Fictional PostgreSQL recovery evidence triage and review decisions
---
# PostgreSQL recovery evidence triage

All examples use invented minute offsets, WAL ranges and timeline identifiers. This is a decision-support teaching pack, not a production restore procedure. Never execute a restore or change a live database based on this pack.

## Recovery point objective (RPO)
For a requested recovery target T and incident time I, the synthetic data loss is I minus T. If that exceeds the approved RPO, return rpo_exceeded. A target after the incident is invalid. Do not silently choose an earlier target.

## Backup and write-ahead log (WAL) continuity
Use only a verified base backup ending at or before the target on the chosen timeline. Require a verified continuous chain of WAL coverage on that same timeline from the backup endpoint to the target. Overlaps are allowed; gaps, unverified segments and mismatched timelines cannot establish coverage. If no backup provides coverage, return insufficient_evidence. Real PostgreSQL timelines, LSNs and recovery history require separate specialist verification.

## Recovery time objective (RTO)
In the fictional model the estimate is backup restore minutes plus ceiling(replay minutes / replay rate). Choose the feasible evidence chain with the lowest estimate, using most recent backup and name only as deterministic tie breakers. If the best estimate exceeds the RTO, return rto_exceeded. Otherwise return ready_for_review, never authorization to execute recovery.

## Review checklist
Verify manifest integrity, backup identity, WAL coverage and timeline history, intended target, RPO and RTO estimates. Confirm independent restore drill results, recovery environment isolation and operator approval before any actual restore. A Knolo receipt proves retrieval integrity, not operational truth.

## Fictional cases
Complete: base end 60, restore 10 minutes, WAL 60–100, target 100, incident 105, RPO 5, RTO 30: ready_for_review (estimate 30).
Gap: WAL starts 61 instead of 60: insufficient_evidence.
Corrupt WAL or wrong timeline: insufficient_evidence.
Unverified base: insufficient_evidence.
Incident 106, target 100, RPO 5: rpo_exceeded.
RTO 29 on complete case: rto_exceeded.
Target equals verified backup end: no WAL required.
Overlapping segments 60–85 and 70–100: complete.
A newer backup may be slower to restore; compare estimates instead of blindly selecting newest.
Future target: invalid.
