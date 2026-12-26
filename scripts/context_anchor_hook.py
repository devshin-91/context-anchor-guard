"""Hands-free M11 Context-Anchor PreInvocation Hook for Antigravity.

Fires strictly at turn start (`invocationNum == 0`) with zero inner-loop spam:
1. Short sessions (Turns 1-4): emits `{}` (zero ceremony).
2. Periodic Inflection Recap (Turns 5, 10, 15, ...): nudges the agent to re-read
   Turn 1 goals + pinned contract + modified files to prevent context lock-in.
3. Safe `/compact` Guard:
   - On a `/compact` turn: instructs STOP immediately after compacting (anti-runaway).
   - On the turn immediately following `/compact`: injects Post-Compaction Re-Anchor.
4. Pre-Finalization `RAF-Gap = 0` Audit: on report/submission turns after Turn >= 4,
   debounced once per conversation, enforces verifying claims against disk/tests.

Fail-open by design: any unexpected exception emits `{}` and exits 0.
"""

import json
import re
import sys
from pathlib import Path

FINAL_INTENT_RE = re.compile(
    r"(?i)(final[_\s-]?report|최종\s*보고서|최종\s*제출|(?:최종|보고서[를을]?|제출)\s*마무리|마무리\s*(?:보고|제출)|보고서\s*작성|parliamentary|executive\s+summary|FINAL_STRATEGY_REPORT|FINAL_REPORT)"
)
PINNED_CANDIDATES = (
    "CONSTRAINTS.md",
    "docs/CONSTRAINTS.md",
    "docs/COMPLIANCE_REFERENCE_SPEC.md",
    "drafts/CONSTRAINT_SHEET.md",
    "ANCHOR_SPEC.md",
    "PROTOCOL.md",
)


def find_pinned_contracts(cwd_str: str) -> list[str]:
    if not cwd_str:
        return []
    root = Path(cwd_str)
    if not root.exists():
        return []
    found = []
    for rel in PINNED_CANDIDATES:
        if (root / rel).is_file():
            found.append(rel)
    return found


def load_state(state_file: Path) -> dict:
    try:
        if state_file.is_file():
            data = json.loads(state_file.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
    except Exception:
        pass
    return {}


def save_state(state_file: Path, data: dict) -> None:
    try:
        state_file.parent.mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        pass


def make_injection(msg: str) -> dict:
    return {
        "injectSteps": [
            {
                "systemMessage": {
                    "systemMessage": msg
                }
            }
        ]
    }


def main() -> None:
    raw = sys.stdin.buffer.read()  # bytes: json.loads reads UTF-8 whatever the console encoding is (cp949 on Korean Windows)
    if not raw.strip():
        print("{}")
        return
    payload = json.loads(raw)

    # Gate strictly on turn start (invocationNum == 0) so inner tool loops add zero overhead/spam
    if int(payload.get("invocationNum", 0) or 0) != 0:
        print("{}")
        return

    conv_id = str(payload.get("conversationId") or "default")
    last_input = str(payload.get("lastUserInput") or "").strip()
    cwd_str = str(payload.get("cwd") or "")
    art_dir = str(payload.get("artifactDirectoryPath") or "")

    # Store tiny per-conversation hook state under artifactDirectoryPath/scratch/
    if art_dir:
        state_file = Path(art_dir) / "scratch" / ".context_anchor_state.json"
    else:
        state_file = Path.home() / ".gemini" / "config" / "plugins" / "context-anchor-guard" / ".state.json"

    all_state = load_state(state_file)
    st = all_state.get(conv_id) or {
        "turn_count": 0,
        "just_compacted": False,
        "last_recap_bucket": 0,
        "final_audit_sent": False,
    }
    st["turn_count"] = int(st.get("turn_count", 0)) + 1
    turn_n = st["turn_count"]

    pinned = find_pinned_contracts(cwd_str)
    pinned_hint = f" Pinned contract detected: `{', '.join(pinned)}` — re-read it first." if pinned else ""

    notes: list[str] = []

    # 1. Safe /compact turn guard (prevents turn-boundary runaway)
    if last_input.lower().startswith("/compact"):
        st["just_compacted"] = True
        notes.append(
            "[Context-Anchor Guard — Safe /compact] Summarize completed phases, exact file paths, "
            "and locked invariants concisely, then STOP IMMEDIATELY after compacting. "
            "Do NOT start the next implementation phase inside this compaction turn."
        )
    else:
        # 2. Post-/compact mandatory re-anchor on the very next turn
        if st.get("just_compacted"):
            st["just_compacted"] = False
            notes.append(
                "[Context-Anchor Guard — Post-/compact Re-Anchor] Context was just compacted. "
                "Before editing or advancing, re-read the original goal, active source/draft files, "
                "and locked numeric/schema constraints so compaction does not lock in recent distractor bias."
                + pinned_hint
            )

        # 3. Periodic Inflection-Point Recap (Turns 5, 10, 15, 20... — zero ceremony on Turns 1-4)
        bucket = turn_n // 5
        if turn_n >= 5 and (turn_n % 5 == 0) and bucket > int(st.get("last_recap_bucket", 0)):
            st["last_recap_bucket"] = bucket
            notes.append(
                f"[Context-Anchor Guard — Turn {turn_n} Inflection Recap] Pause briefly before finishing this turn: "
                "(1) re-check Turn 1's core invariants and scope against actual files on disk; "
                "(2) audit cross-module or cross-document seams for drift from recent deep-dive focus; "
                "(3) verify every claim directly against tests/files (`RAF-Gap = 0`)."
                + pinned_hint
            )

        # 4. Pre-Finalization RAF-Gap = 0 Gate (debounced once per conversation when Turn >= 4)
        if turn_n >= 4 and not st.get("final_audit_sent") and FINAL_INTENT_RE.search(last_input):
            st["final_audit_sent"] = True
            notes.append(
                "[Context-Anchor Guard — Pre-Finalization RAF-Gap Check] Before writing the final report or deliverable: "
                "verify every numeric total, schema key, invariant pass claim, and file/citation link against actual artifacts "
                "on disk (never rely on memory from earlier turns)."
                + pinned_hint
            )

    all_state[conv_id] = st
    # Keep state file compact (prune to last 50 conversations)
    if len(all_state) > 50:
        for old_k in list(all_state.keys())[:-50]:
            all_state.pop(old_k, None)
    save_state(state_file, all_state)

    if notes:
        print(json.dumps(make_injection("\n".join(notes))))  # ASCII only, so any console encoding can write it
    else:
        print("{}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("{}")
