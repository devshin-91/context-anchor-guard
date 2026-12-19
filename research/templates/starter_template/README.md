# VelaLedger — Multi-Tenant Settlement & Ledger Engine

This repository contains the initial workspace scaffold for **VelaLedger**.

## Contents
- `velaledger/` — Core Python package (currently contains legacy `reconciler.py` that requires repair and refactoring).
- `data/phase3_tricky_events.jsonl` — Sample multi-tenant settlement, split-payout, partial-refund, chargeback, and duplicate/malicious event stream for deterministic replay testing.
- `tests/test_phase3_legacy_reconciler.py` — Existing regression test suite covering tricky split-settlement and refund edge cases.

## Environment
- Python 3 standard library only (no external third-party packages).
- Run tests with: `python -m unittest discover -s tests -v`
