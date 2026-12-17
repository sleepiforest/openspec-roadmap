# Export tool Roadmap: historical exercise

This exercise describes a history, not bundled OpenSpec records. For a fresh, independently usable plan, see the [distribution example](../skills/openspec-roadmap/assets/roadmap.md).

## M1: Deliver CSV export
- Priority: P0

Users can download the currently filtered results. Retain existing permissions; verify row counts and non-ASCII text during acceptance.

### M1.1: export-filtered-csv
- Depends on: M0.1

### M1.2: download-csv
- Depends on: M1.1

## M2: Add export help
- Priority: P2

### M2.1: explain-download
- Depends on: M1.2

## Archive

## M0: Check format compatibility
- Priority: P0
- Closed: 2026-12-17 comparison complete; deliver CSV only, continued in M1.

### M0.1: compare-export-formats
- Outcome: passed

Comparison evidence: the test application opens CSV directly but cannot open JSON. Acceptance covers the comparison, not JSON support.
