# Context Anchor Guardrails (M11 Anti-Drift Discipline)

Empirically calibrated across 79 clean-room sessions (Gemini 4 & Claude Sonnet 5.5; AGY & Claude Code). Keep short tasks zero-ceremony; enforce anchoring automatically on multi-phase work.

1. **Triage First (Zero Ceremony on Short Tasks):**
   - For quick fixes (<= 2 files, <= 3 turns, single clear requirement), execute directly without creating contract files or running recaps.
2. **Pin a 1-Page Contract on Multi-Phase Tasks (`M11`):**
   - When a task spans `>= 3` phases, `>= 4` turns, or `>= 5` hard invariants/schemas/numeric caps, create a concise 1-page pinned contract file (e.g., `docs/CONSTRAINTS.md` or `CONSTRAINTS.md`) in Turn 1 locking exact formulas, schemas, error codes, and caps. Re-read it at phase transitions and before finalizing.
3. **Inflection-Point Self-Recap (Break Context Lock-In):**
   - After any deep-dive debugging loop (`>= 2` consecutive turns on one module/sub-problem) or before writing a final report/deliverable, pause and re-read Turn 1's goal, the pinned contract, and the actual modified files end-to-end. Patch cross-module seam gaps (code, tests, cross-document arithmetic) before advancing.
4. **Zero `RAF-Gap` (Report-Artifact Fidelity):**
   - Never claim an invariant, schema, or check passed in a summary/report unless directly verified against the actual file on disk or command output after the latest edit.
5. **Safe `/compact` & Anti-Swarm Default:**
   - Never run bare `/compact` mid-drift without stopping right after compaction and re-reading the pinned contract + active files on the next turn (unanchored `/compact` amplifies recent distractor lock-in and risks turn-boundary runaway).
   - Default to a single focused agent (`M11`) over `/swarm` for tightly coupled specs (multi-agent swarms hide `3x` worker tokens and increase cross-module seam drift).
6. **Anti-Learned-Helplessness on Transient Tool Errors:**
   - If a tool or shell hook throws an environmental/permission error on one turn, never assume the block persists across later turns without re-testing or checking an alternate path.
