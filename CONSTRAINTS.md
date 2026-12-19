# Locked Constraints & Release Contract (`context-anchor-guard` v1.0.0)

- **Goal**: Publish an empirically grounded Antigravity plugin + Claude Code skill (`context-anchor-guard`) and a clean 79-session technical report to `https://github.com/devshin-91/context-anchor-guard`.
- **Hard Invariants**:
  - `R-01` (**Target Account & Attribution**): Push to `devshin-91` (`devshin91@gmail.com` / `130268717+devshin-91@users.noreply.github.com`) with `Co-authored-by: antigravity <259228136+antigravity-bot@users.noreply.github.com>` so both `devshin-91` and `antigravity-bot` appear in GitHub Contributors. Restore prior active `gh` account (`hobby-programmer-5000`) after push.
  - `R-02` (**License**): MIT License (`LICENSE`, Copyright 2026 Chansu Shin).
  - `R-03` (**Zero Privacy / Secret Leaks**): ZERO API keys, ZERO personal absolute home paths, ZERO raw `.stream.ndjson` dumps or `.settings.json` committed.
  - `R-04` (**100% Metric Fidelity, Zero `RAF-Gap`**): Every single number in `README.md` and `TECHNICAL_REPORT.md` MUST match `research/data/summary_79_sessions.json` & `.csv` verbatim (total = 79 sessions: 56 main + 23 Swarm workers; 48 AGY + 19 AGY workers + 8 Claude Code API + 4 CC workers; 0 leaks; 0 Claude Opus; $35.31 sum of rounded CC API rows).
  - `R-05` (**Anti-Slop Gate**): Both `README.md` and `TECHNICAL_REPORT.md` MUST pass `slop_engine.py scan` (`tech` genre) with 0 invisible Unicode artifacts and natural Korean technical prose (no `단순히 A가 아니라 B`, no `렌즈/축/기둥/층위/짚다`, no fluff closers, no emoji confetti).
  - `R-06` (**Reference Fact-Check Gate**): Both `README.md` and `TECHNICAL_REPORT.md` MUST pass `python -m ref_factcheck check <file> --tier 1 --format compact_diff` with 0 FAILs, and all relative repository links must resolve to existing files.
  - `R-07` (**Phases & Contributors Separation**): Clearly document Phases 1–4 of the study and explicitly separate human (`@devshin-91`: hypothesis, experimental direction, quota/budget governance, editorial judgment) vs AI (`Antigravity`: harness engineering, isolated execution, automated forensic auditing, plugin/hook implementation) roles.
- **Final Verification Commands**:
  - `python scripts/test_hook.py` (8/8 PASS)
  - `python slop_engine.py scan README.md --genre tech` & `TECHNICAL_REPORT.md --genre tech`
  - `python -m ref_factcheck check README.md --tier 1 --format compact_diff` & `TECHNICAL_REPORT.md`
  - Secret & local-path grep check (API key prefixes, local usernames, and local file URIs) across all staged files before `git commit`.
