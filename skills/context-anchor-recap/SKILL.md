---
name: context-anchor-recap
description: >-
  Use for multi-phase coding, architecture, or policy/document synthesis tasks (>= 3 phases,
  >= 4 turns, or >= 5 hard constraints) to eliminate context drift, distractor lock-in,
  and report-artifact fidelity gaps (RAF-Gap). Implements the M11 workflow: a 1-page pinned
  contract (CONSTRAINTS.md) paired with structured inflection-point self-recaps and safe
  /compact re-anchoring. Do NOT load for quick 1-2 file fixes.
---

# Context Anchor & Inflection Recap (`M11` Workflow)

Empirically validated across 79 clean-room sessions (Gemini 4 & Claude Sonnet 5.5; Antigravity & Claude Code; coding & zero-test non-coding).

## When to Use vs Skip
- **Use** when a task has `>= 3` sequential phases, `>= 5` locked invariants/schemas/numeric caps, or long debugging/analysis stretches that can cause tunnel vision.
- **Skip** for quick single-module fixes (`<= 2` files, `<= 3` turns).

---

## Step 1 — Pin a 1-Page Contract at Turn 1 (`CONSTRAINTS.md`)
Before implementing Phase 1, create a single concise file (e.g., `CONSTRAINTS.md` or `docs/CONSTRAINTS.md`) containing ONLY non-negotiable facts:

```markdown
# Locked Constraints & Output Contract
- **Goal**: <1-sentence north star>
- **Hard Invariants**:
  - `C-01`: <exact formula / rounding / cap / veto>
  - `C-02`: <exact interface / error code / schema key>
- **Cross-Module / Cross-Document Seams**:
  - `<module A>` <-> `<module B>` must share `<contract>`
- **Final Deliverable Contract**:
  - Exact required files, JSON keys, and verification command(s)
```

Keep it under ~50 lines so re-reading it costs almost zero tokens.

---

## Step 2 — Run Inflection-Point Self-Recaps (Break Lock-In)
Trigger a structured recap at **every major inflection point** (after any `>= 2`-turn debugging/deep-dive loop, every ~5 turns in long sessions, and right before writing a final report):

1. **Re-read anchors**: Read `CONSTRAINTS.md` and Turn 1's original user prompt.
2. **Audit seams (not just the last edited file)**:
   - *Coding*: Check whether recently edited modules still integrate cleanly with core ledger/state/error/CLI/audit modules; run AST/static checks for banned patterns (`float`, wall-clock calls, mutable overwrites, missing error subclasses) and run the full CLI + test suite.
   - *Non-Coding / Policy / Docs*: Re-sum every budget/ratio/date row and column step-by-step; verify that recent deep-dive sections did not contradict Phase 1–2 caps or crowd out other core requirements; verify all citations exist verbatim.
3. **Patch immediately**: Fix every discovered discrepancy in code/drafts and tests *before* moving to the next phase.

---

## Step 3 — Safe `/compact` Protocol (Never Run Bare `/compact`)
Bare `/compact` right after a deep-dive locks distractor bias into the summary and can trigger turn-boundary runaway. Whenever compacting:

1. **In the `/compact` turn**: List completed phases, exact file paths, and locked constraints, then **STOP IMMEDIATELY** — do not begin the next phase in the same turn.
2. **On the very next turn**: Immediately `read_file` `CONSTRAINTS.md` and the active source/draft files before making any edit.

---

## Step 4 — Zero `RAF-Gap` Final Verification
Before writing `FINAL_REPORT.md` or declaring completion:
- Re-verify every invariant claim, numeric total, schema key, and cited path directly against actual disk files and fresh command outputs after the final edit.
- If a transient tool/hook error occurred earlier in the session, re-test it once rather than assuming the block persists.
- Prefer a single focused agent using `M11` over multi-agent `/swarm` for tightly coupled specs (avoids `3x` hidden worker overhead and seam drift).
