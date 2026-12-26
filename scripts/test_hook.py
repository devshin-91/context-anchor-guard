"""Unit test for context_anchor_hook.py covering all 8 trigger & debounce paths."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK = Path(__file__).resolve().parent / "context_anchor_hook.py"

with tempfile.TemporaryDirectory() as td:
    td_p = Path(td)
    art = td_p / "artifacts"
    ws = td_p / "workspace"
    ws.mkdir()
    (ws / "CONSTRAINTS.md").write_text("# Locked Constraints\n", encoding="utf-8")

    def fire(inv_num: int, user_input: str, cid: str = "conv-test-1") -> dict:
        payload = {
            "conversationId": cid,
            "invocationNum": inv_num,
            "initialNumSteps": 10,
            "lastUserInput": user_input,
            "cwd": str(ws),
            "artifactDirectoryPath": str(art),
            "hookEventName": "PreInvocation",
        }
        p = subprocess.run(
            [sys.executable, str(HOOK)],
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        return json.loads(p.stdout.strip())

    assert fire(1, "fix bug") == {}
    for t in range(1, 5):
        assert fire(0, f"turn {t} work") == {}
    m5 = fire(0, "turn 5 work")["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "Turn 5 Inflection Recap" in m5 and "CONSTRAINTS.md" in m5
    m6 = fire(0, "/compact summarize phases 1-3")["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "Safe /compact" in m6 and "STOP IMMEDIATELY" in m6
    m7 = fire(0, "proceed to phase 4")["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "Post-/compact Re-Anchor" in m7 and "CONSTRAINTS.md" in m7
    m8 = fire(0, "최종 보고서 작성해줘")["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "Pre-Finalization RAF-Gap Check" in m8
    assert fire(0, "최종 보고서 오타 하나만 고쳐줘") == {}
    m10 = fire(0, "continue")["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "Turn 10 Inflection Recap" in m10

    # Korean Windows: the payload is raw UTF-8 while Python's own default encoding is cp949.
    def fire_cp949(user_input: str, cid: str) -> dict:
        payload = {"conversationId": cid, "invocationNum": 0, "lastUserInput": user_input, "cwd": str(ws),
                   "artifactDirectoryPath": str(art)}
        p = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                           capture_output=True, check=True, env=dict(os.environ, PYTHONUTF8="0", PYTHONIOENCODING="cp949"))
        return json.loads(p.stdout.decode("utf-8"))

    replies = [fire_cp949(text, "conv-cp949") for text in ("작업 — 1", "작업", "작업", "최종 보고서 작성해줘", "작업")]
    assert replies[:3] == [{}, {}, {}]
    assert "Pre-Finalization RAF-Gap Check" in json.dumps(replies[3]) and "Turn 5 Inflection Recap" in json.dumps(replies[4])

    # "마무리" about ordinary work must not use up the once-per-conversation final check.
    for t in range(1, 4):
        assert fire(0, "work", "conv-finish") == {}
    assert fire(0, "로그인 함수 마무리해줘", "conv-finish") == {}
    assert "Pre-Finalization" not in json.dumps(fire(0, "이 화면도 마무리하자", "conv-finish"))
    assert "Pre-Finalization" in json.dumps(fire(0, "보고서를 마무리해줘", "conv-finish"))
    print("ALL HOOK SCENARIO ASSERTIONS PASSED!")
