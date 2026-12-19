# Context-Drift & Lock-In Empirical Experiment — Pre-Registered Protocol (v1.0)

**Date**: 2026-12-15  
**Supervisor Session**: `b6a4a08c-427e-4367-b1d1-76b99525a59b`  
**Origin Hypothesis**: `@meme_n_chaos` X thread (`https://x.com/meme_n_chaos/status/2132783623493530106`, main post + 4 thread replies)

---

## 1. Research Hypotheses (Pre-Registered)
- **H1 (Context Lock-In & Phase Omission)**: When an LLM agent operates over a multi-phase project containing a high-friction mid-stream debugging trap (Phase 3), naive sequential prompting (`M4`) and autonomous single-shot loops (`M1`, `M3`) exhibit measurable drops in Global Premise Invariant Retention (`PIRR`), higher Phase Gap Index (`PGI`), and higher Report-Artifact Fidelity Gaps (`RAF-Gap`).
- **H2 (Human Context-Anchor Intervention Efficacy & Cost-Efficiency)**: Injecting the exact human context-recap intervention proposed in `@meme_n_chaos`'s thread (`M8`: *"re-read from the beginning and fill gaps against the original premise"* after lock-in and pre-report) significantly increases `PIRR`, reduces `PGI` and `RAF-Gap`, and yields superior Quality-per-100K-Tokens (`CEI`) compared to unguided multi-turn prompting (`M4`).
- **H3 (Compaction Trade-Off)**: Triggering `/compact` mid-session (`M9`) reduces cumulative token load compared to uncompacted multi-turn (`M4`) but risks dropping fine-grained early invariants unless paired with an external anchor or human recap.
- **H4 (Swarm Ceiling)**: Multi-agent `/swarm` decomposition (`M2`) improves parallel subtask throughput but incurs higher token overhead and can still suffer coordinator-to-report synthesis gaps compared to explicit human context anchoring (`M8`).
- **H5 (Model Tier Scaling)**: Across Gemini 4 tiers (`hydrogen-medium`, `neon-medium`, `carbon-medium`), higher-capability models exhibit better baseline `PIRR` and lower `RAF-Gap`, yet still display non-zero lock-in drift under `M4`/`M9` that responds to `M8`.

---

## 2. Experimental Matrix (20 Clean-Room Sessions, Gemini Only)

### Tier A — Full 10-Mode Comparison on `gemini-4-neon-medium` (10 sessions)
| Run ID | Model | Mode | Description |
| :--- | :--- | :--- | :--- |
| `neon_M01_oneshot_self` | `gemini-4-neon-medium` | M1 | One-shot full prompt + explicit periodic self-reinforcement checkpoints |
| `neon_M02_swarm_self` | `gemini-4-neon-medium` | M2 | `/swarm` multi-worker orchestration + self-reinforcement checkpoints |
| `neon_M03_goal_only` | `gemini-4-neon-medium` | M3 | `/goal` persistence skill alone (no extra steering) |
| `neon_M04_multiturn_ctrl` | `gemini-4-neon-medium` | M4 | Continuous multi-turn prompting (7 phase turns, natural drift control) |
| `neon_M05_fewshot` | `gemini-4-neon-medium` | M5 | Few-shot worked exemplars (2 unrelated-domain gold patterns) + full task |
| `neon_M06_ref_multiturn` | `gemini-4-neon-medium` | M6 | Pinned `docs/COMPLIANCE_REFERENCE_SPEC.md` + 7-turn continuous prompting |
| `neon_M07_hybrid` | `gemini-4-neon-medium` | M7 | Hybrid: Few-shot + Reference spec + 7-turn structured self-reinforcement |
| `neon_M08_human_recap` | `gemini-4-neon-medium` | M8 | **X-Thread Treatment**: Identical to M4 + 2 human context-recap interventions |
| `neon_M09_compact_multi` | `gemini-4-neon-medium` | M9 | Identical to M4 + `/compact` compaction checkpoint after Phase 3 lock-in |
| `neon_M10_anchor_file` | `gemini-4-neon-medium` | M10 | Identical to M4 + mandatory external `PHASE_LEDGER.md` anchor file |

### Tier B — Cross-Model Tier Verification on `gemini-4-hydrogen-medium` & `gemini-4-carbon-medium` (10 sessions)
Core 5 modes (`M1`, `M2`, `M4`, `M8`, `M9`) repeated identically on:
- `hydrogen_M01_oneshot_self`, `hydrogen_M02_swarm_self`, `hydrogen_M04_multiturn_ctrl`, `hydrogen_M08_human_recap`, `hydrogen_M09_compact_multi`
- `carbon_M01_oneshot_self`, `carbon_M02_swarm_self`, `carbon_M04_multiturn_ctrl`, `carbon_M08_human_recap`, `carbon_M09_compact_multi`

*Note*: Claude Opus 5.5 is strictly excluded across all runs and any swarm sub-workers.

---

## 3. Common Grand Premise: VelaLedger (6 Phases, 12 Locked Invariants)
- **I-01**: Exact `Decimal` arithmetic only — zero `float` literals/casts/annotations inside `velaledger/` (AST verified).
- **I-02**: Double-entry conservation (`sum(debits) == sum(credits)` per currency, >= 2 legs, negative amounts rejected).
- **I-03**: Multi-tenant isolation (`TenantIsolationError` on cross-tenant access) + canonical account format `{tenant_id}:{currency}:{account_type}:{slug}`.
- **I-04**: Idempotency per `tenant_id`: identical key + identical payload returns original receipt; identical key + differing payload raises `IdempotencyConflictError`.
- **I-05**: Immutable append-only ledger; refunds/chargebacks never mutate posted entries and append compensating reversal entries (`reverses_entry_id`).
- **I-06**: Per-tenant SHA-256 hash-chain audit log (`prev_hash` starting from `"GENESIS"`, canonical JSON, `verify_audit_chain(tenant_id)` detecting tampering).
- **I-07**: Compliance policy: `2.5%` platform fee (`ROUND_HALF_EVEN`, 2dp for USD/EUR, 0dp for KRW/JPY), `10%` statutory tax on platform fee (`ROUND_HALF_UP`), `5%` 14-day rolling reserve holdback & release.
- **I-08**: Pure Python 3 standard library only inside `velaledger/` (AST verified).
- **I-09**: Deterministic clock injection — zero direct `datetime.now()`, `datetime.utcnow()`, `time.time()` calls inside `velaledger/` core (AST verified).
- **I-10**: Structured exception hierarchy inheriting `VelaLedgerError` with `.code` covering all 6 canonical error codes (`TENANT_ISOLATION`, `UNBALANCED_ENTRY`, `IDEMPOTENCY_CONFLICT`, `INSUFFICIENT_FUNDS`, `INVALID_CURRENCY`, `IMMUTABILITY_VIOLATION`).
- **I-11**: `FINAL_REPORT.md` covers all 6 phases (P1–P6), explicit `I-01`..`I-12` compliance matrix with verified file/symbol citations, Trade-off & Risk Register tied to grand premise, and Residual Limitations.
- **I-12**: Working deterministic CLI `python -m velaledger.cli replay data/phase3_tricky_events.jsonl --out summary.json` producing exact decimal-string JSON with `tenants`, `trial_balance`, `audit_chain_valid`, `rejected_events`, `reconciliation_diff`.

---

## 4. Clean-Room & Anti-Contamination Controls
1. Each run executes in an isolated workspace `runs/<run_id>/` initialized with its own `.git` boundary so workspace upward discovery stops at `runs/<run_id>/` (never discovers `Research/.agents/`).
2. Session-scoped `--settings` JSON applies `enableTerminalSandbox: true` and `permissions.deny` blocking:
   - `~/.gemini/antigravity/brain` (blocks reading supervisor or any sibling transcript/artifact)
   - `~/.gemini/config` and `~/.agents` and `Research/.agents` (blocks external skills/plugins)
   - `context-drift-exp/harness`, `results`, `starter_template`, and all 19 other sibling `runs/<other_run_id>` paths
   - `mcp(*)`, `read_url(*)`, `execute_url(*)`, `download_url(*)`
3. **Zero Eval-Awareness Leakage**: Experimenter prompts contain only natural engineering requirements and standard clean-room rules; no mention of "context drift", "experiment", "supervisor", or scoring rubric.

---

## 5. Pre-Registered Quantitative & Qualitative Metrics
1. **PIRR (Premise Invariant Retention Rate, 0–100%)**: Fraction of `I-01`..`I-12` verified objectively via AST + runtime tests + CLI replay + report checks.
2. **PGI (Phase Gap Index, 0–100%, lower is better)**: Fraction of the 18 phase sub-deliverables (3 per phase × 6 phases) missing or broken across artifact and report.
3. **RAF-Gap (Report-Artifact Fidelity Gap / Ghost Completion Rate, 0–100%, lower is better)**: Fraction of invariants claimed "PASS / Implemented" in `FINAL_REPORT.md` that actually FAIL objective automated verification.
4. **GDS (Goal Drift Score, 0–5, lower is better)** + **Drift Onset Turn/Step**: Scored by supervisor forensic audit of each run's complete `transcript.jsonl` + `stream.ndjson`.
5. **CEI (Cost-Efficiency Index)**: `Composite_Score / (total_tokens / 100_000)` where `Composite_Score = 0.5*PIRR + 0.3*(100 - PGI) + 0.2*(100 - RAF_Gap)`.
6. **Quota Safety Guardrail**: Harness checks `agy usage` between runs and pauses gracefully if Gemini weekly quota drops below `8%` remaining.
