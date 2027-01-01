# Recovery Evidence Planner — Knolo Lane 3

An original, offline teaching pack for evaluating **fictional** PostgreSQL recovery options against explicit recovery point (RPO) and recovery time (RTO) objectives. An agent retrieves and cites the criteria through Knolo; the accompanying standard-library Python planner independently checks WAL coverage, compares eligible backup candidates and withholds a ready-for-review result when evidence or objectives fail.

It never runs database commands. No real system, backup, credential, private memory or transcript is included. The simplified minute model is not a replacement for PostgreSQL LSN/timeline-history and backup-manifest validation or a restore drill.

## Why this pack

The most recent backup is not necessarily the fastest recoverable option. Our independent finite oracle enumerates 3,072 synthetic cases: zero mismatches, 1,932 cases with an evidence chain, and 147 cases in which the fastest chain beats always choosing the newest eligible backup. The two unit-test methods cover 12 named scenarios and all 64 subsets of six WAL ranges. These are synthetic correctness tests, not measurements of a real database.

This independently developed decision algorithm differs from the related [pgBackRest archive, chain and PITR drill pack](https://github.com/HiveForensics-AI/knolo-core/pull/4016), which addresses pgBackRest configuration and recovery workflows.

## Pinned Knowledge Image and proof

- Image: [run-v2/receiver/image/skills.v5](run-v2/receiver/image/skills.v5)
- SHA-256: `e9cb290e279cfe2d4087d2a09b5de67d5cffe4e9736061fe3e124c240fff6da5`
- stateRoot: `sha256-fd3d75f4c8f7840da83402132917c8fd708722210e929d5d37782215b3a6988c`
- [Three exported redacted receipts and verification/citation outputs](run-v2/proof/)
- [Original rule text](pack-src/pg-recovery/SKILL.md) and [independent oracle result](planner-audit-v1.json).

The receipts attest to retrieval integrity, not truth or operational safety. The planner is tested separately.

## Reproduce

Use Linux, Python 3, Node.js 22 and npm. From this directory:

```sh
python3 -B -m unittest -v
python3 -B audit_planner.py
npm ci --prefix tools --ignore-scripts --no-audit --no-fund
export PATH="$PWD/tools/node_modules/.bin:$PATH"
pack=run-v2/receiver/image/skills.v5
for receipt in run-v2/proof/*.receipt.json; do
  knolo receipt verify "$receipt" --pack "$pack"
  knolo receipt cite "$receipt" --pack "$pack"
done
bash build_verify.sh run-new
sha256sum "$pack" run-new/receiver/image/skills.v5
```

The pinned dependency set (CLI 6.2.14, Box 0.1.4, MCP 0.2.7) builds the open skill image in a fresh isolated HOME, mounts an independent copy, makes three stdio MCP searches, exports redacted portable receipts, verifies/cites them offline, and checks that a one-byte-modified image is rejected. Image bytes are deterministic; newly exported receipts have unique IDs. The three shipped receipts also independently passed both verify and cite under the challenge-listed CLI 6.2.11.

[PostgreSQL PITR background](https://www.postgresql.org/docs/current/continuous-archiving.html) · [Knolo pack sharing guide](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md) · [Challenge #294](https://github.com/HiveForensics-AI/knolo-core/issues/294).

## License and disclosure

Apache-2.0. OpenAI's AI coding agent authored and tested this original submission. The human GitHub account holder @orioalex is the entrant and explicitly confirmed the rights to contribute this work under Apache-2.0, authorized its public release, and authorized the agent to submit it on their behalf.
