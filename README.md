# context-anchor-guard

긴 멀티턴 작업에서 AI 에이전트가 직전 디버깅이나 특정 하위 주제에 갇혀 초기 요구사항을 놓치는 **컨텍스트 록인(Context Lock-In)**과, 보고서에는 통과했다고 쓰면서 실제 산출물은 어긋나는 **보고서-실물 괴리(`RAF-Gap`)**를 막기 위한 Antigravity 플러그인과 Claude Code 스킬입니다.

Google `Gemini 4` (`Hydrogen`, `Neon`, `Carbon`)와 Anthropic `Claude Sonnet 5.5`를 두 에이전트 하네스(`Antigravity CLI`, `Claude Code 2.1.352 --bare`)에서 총 **79개 클린룸 격리 세션**(56개 메인 세션 + 23개 Swarm 워커, 외부 유출 0건)으로 측정한 결과를 바탕으로 만들었습니다. 전체 측정 근거와 데이터는 [TECHNICAL_REPORT.md](TECHNICAL_REPORT.md)와 [summary_79_sessions.csv](research/data/summary_79_sessions.csv)에 공개되어 있습니다.

---

## 실험에서 얻은 실무 팁 2가지

### 1. 작업 시작 시 1장짜리 고정 계약서(`CONSTRAINTS.md`)를 만들고 변곡점마다 처음부터 대조 회고한다 (`M11`)
- 회고 한 마디(`M08`)만 넣어도 세션당 5~11건의 숨은 코드·문서 결함이 잡혔습니다.
- 여기에 1장짜리 고정 계약서 파일을 붙인 `M11` 조합은 `Gemini 4`와 `Claude Sonnet 5.5`, `AGY`와 `Claude Code`, 7턴과 20턴 코딩 벤치마크 전 구간에서 **`PIRR 100.0% · RAF-Gap 0.0%`**를 유지했습니다.
- 저비용 고속 모델(`Gemini 4 Hydrogen + M11`, 1.79M gross tokens, 359초)이 상위 플래그십 모델(`Carbon M04`, 6.38M, 1,801초)과 `Carbon Swarm`(2,463초)보다 높은 구조 정합성(`ArchInt 87.5%` vs `62.5%` / `37.5%`)을 기록했습니다.

### 2. 단독 `/compact`와 밀결합 `/swarm`을 피하고, 압축은 '즉시 정지 + 다음 턴 재열람'과 묶어 쓴다
- 단독 `/compact`(`M09`)는 `AGY`와 `Claude Code` 네이티브 압축 양쪽 모두에서 `ArchInt 37.5%`로 최하위였습니다. 20턴 코딩에서는 캐시 토큰만 줄고(`-39.4%`) 비캐시 토큰(`+28.4%`)과 실행 시간(`+35.8%`)은 늘었으며, 깨진 CLI 스키마(`CLI_OK 0/18`)를 고치지 못했습니다.
- 단위 테스트가 없는 비코딩 정책 벤치마크(`ApexGrid 2035`)에서는 심층 분석 직후 `/compact`가 오히려 직전 주제 편향(`SMR_bias`)을 양 벤더 모두 최고치(`Neon 47.4%`, `Sonnet 45.7%`)로 높였습니다.
- `/swarm`을 100% 토큰 계측한 결과, 실제 연산량의 `67.6~71.6%` (`Coordinator` 단독 대비 `3.09~3.52배`)가 워커 서브프로세스에 숨겨져 있었고, 이음새 이탈로 단일 에이전트 `M11`보다 낮은 점수를 냈습니다.

---

## 설치 및 적용 방법

### Antigravity (플러그인 전체: 상시 규칙 + 스킬 + 자동 `PreInvocation` 훅)
```bash
agy plugin install https://github.com/devshin-91/context-anchor-guard
```
로컬에 복제했다면 `~/.gemini/config/plugins/context-anchor-guard/`에 복사해 바로 활성화할 수 있습니다. 끄고 싶을 때는 아래 명령을 실행합니다.
```bash
agy plugin disable context-anchor-guard
```

### Claude Code (스킬 적용)
[skills/context-anchor-recap/SKILL.md](skills/context-anchor-recap/SKILL.md) 폴더를 `~/.claude/skills/context-anchor-recap/`에 복사하면 `/context-anchor-recap`으로 호출하거나 다단계 작업 시 자동 로드됩니다.

### 무인 `PreInvocation` 훅 동작 조건
[scripts/context_anchor_hook.py](scripts/context_anchor_hook.py)는 표준 라이브러리만 사용하며 턴 시작(`invocationNum == 0`)에만 실행됩니다. 내부 도구 호출 루프에는 끼어들지 않습니다.

| 조건 | 훅 동작 | 목적 |
| :--- | :--- | :--- |
| Turn 1~4, 또는 `invocationNum > 0` | 출력 없음 (`{}`) | 짧은 질문·단일 수정에 지연과 토큰 낭비 방지 |
| Turn 5, 10, 15, ... | 변곡점 회고 지시 주입 (`CONSTRAINTS.md` 자동 탐지) | 사람이 직접 회고를 지시하지 않아도 드리프트 점검 |
| `/compact` 입력 시 | 압축 직후 즉시 정지 지시 주입 | 턴 경계 폭주 방지 |
| `/compact` 바로 다음 턴 | `CONSTRAINTS.md` 및 활성 파일 재열람 지시 주입 | 압축 요약의 편향 고착화 방지 |
| Turn 4 이후 최종 보고서·제출 요청 (1회) | 디스크·테스트 실물 대조 지시 주입 | 보고서-실물 괴리(`RAF-Gap`) 차단 |

훅 단위 테스트 실행:
```bash
python scripts/test_hook.py
```

---

## 연구 진행 Phase

| Phase | 범위 | 세션 수 | 핵심 검증 내용 |
| :--- | :--- | :---: | :--- |
| **Phase 1 (V1 Core)** | `Gemini 4 Hydrogen / Neon / Carbon` × 10모드 (`VelaLedger`) | 20 메인 + 15 워커 | 컨텍스트 록인, `M08` 회고 효과(`ArchInt 79.2%`), `M09` 턴 폭주, `M02` Swarm 최하위(`41.7%`) 확인 |
| **Phase 2 (V2 Tracks 1–3A)** | `M11`/`M12` 최적화, `Claude Sonnet 5.5` 복제, `Neon` $n=3$ 반복 | 16 메인 | 양 벤더 8/8 `StrPIRR 100%`, `Neon` $n=3$ 정확 단측 순열검정 $p=0.0500$ 확보 |
| **Phase 3 (V2 Tracks 4–5B)** | 20턴 망각곡선, 100% 계측 Swarm, 비코딩 `ApexGrid 2035` (4×2) | 12 메인 + 4 워커 | 20턴 `/compact` 캐시 역설, Swarm `3.09배` 은닉 실측, 무테스트 비코딩 8/8 대칭 검증 |
| **Phase 4 (V3 Tier 3A–3C)** | `Claude Code 2.1.352 --bare` API 크로스-하네스 (`$35.31`) | 8 메인 + 4 워커 | 네이티브 `/compact` 동일 실패(`ArchInt 37.5%`), Swarm `3.52배`, 20턴 `M11` 613테스트 완주 |
| **Phase 5 (Tooling)** | `context-anchor-guard` 플러그인·스킬·훅 구현 및 검증 | - | 규칙(`AGENTS.md`), 스킬(`SKILL.md`), 자동 `PreInvocation` 훅(8/8 테스트 통과) 배포 |

---

## 저장소 구조

| 경로 | 설명 |
| :--- | :--- |
| [TECHNICAL_REPORT.md](TECHNICAL_REPORT.md) | 79개 클린룸 세션 기술 보고서 |
| [CONSTRAINTS.md](CONSTRAINTS.md) | 본 릴리스에 직접 적용한 `M11` 1장 계약서 |
| [plugin.json](plugin.json), [hooks.json](hooks.json) | Antigravity 플러그인 및 훅 매니페스트 |
| [rules/AGENTS.md](rules/AGENTS.md) | 초경량 상시 가드레일 (~1.3 KB) |
| [skills/context-anchor-recap/SKILL.md](skills/context-anchor-recap/SKILL.md) | `M11` 온디맨드 실행 런북 |
| [scripts/context_anchor_hook.py](scripts/context_anchor_hook.py), [scripts/test_hook.py](scripts/test_hook.py) | 무인 `PreInvocation` 훅과 8종 단위 테스트 |
| [research/PROTOCOL.md](research/PROTOCOL.md) | 사전 등록 클린룸 실험 프로토콜 |
| [research/data/summary_79_sessions.json](research/data/summary_79_sessions.json), [summary_79_sessions.csv](research/data/summary_79_sessions.csv) | 정제된 79세션 전체 집계 데이터 |
| [research/templates/](research/templates/) | `VelaLedger` 코딩 스캐폴드 및 `ApexGrid 2035` 비코딩 메모 4종 |

---

## Contributors

| 기여자 | 역할 |
| :--- | :--- |
| **Chansu Shin ([@devshin-91](https://github.com/devshin-91))** | 원가설 수립(컨텍스트 록인·인간 맥락 환기·`/compact` 및 `/swarm` 한계), 실험 트랙 및 Phase 의사결정, 쿼터·API 예산 통제, 크로스-하네스 검증 지시, 최종 결과 해석 및 릴리스 승인 |
| **Antigravity ([@antigravity-bot](https://github.com/antigravity-bot))** | 클린룸 벤치마크(`VelaLedger`, `ApexGrid 2035`) 및 자동 채점 하네스 구현, 79개 격리 세션 실행·포렌식 감사·통계 집계, `context-anchor-guard` 플러그인·스킬·훅 구현 및 기술 보고서 초안 정리 |

---

## License

[MIT License](LICENSE) (Copyright (c) 2026 Chansu Shin, `@devshin-91`)
