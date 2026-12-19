# 긴 멀티턴 AI 에이전트 작업의 컨텍스트 록인, 압축 역설, Swarm 이음새 이탈 실증 기술 보고서

| 항목 | 내용 |
| :--- | :--- |
| 작성 기준 | 2026-12-19 (79개 클린룸 격리 세션 완주 후 집계) |
| 원시 집계 데이터 | [research/data/summary_79_sessions.csv](research/data/summary_79_sessions.csv), [research/data/summary_79_sessions.json](research/data/summary_79_sessions.json) |
| 사전 등록 프로토콜 | [research/PROTOCOL.md](research/PROTOCOL.md) |
| 실무 도구화 결과물 | [rules/AGENTS.md](rules/AGENTS.md), [skills/context-anchor-recap/SKILL.md](skills/context-anchor-recap/SKILL.md), [scripts/context_anchor_hook.py](scripts/context_anchor_hook.py) |

---

## 1. 요약

다단계 소프트웨어 구현과 문서 합성에서 AI 에이전트가 초기 제약을 놓치는 원인을 검증하기 위해 2개 벤더(`Google Gemini 4`, `Anthropic Claude Sonnet 5.5`)와 2개 하네스(`Antigravity CLI`, `Claude Code 2.1.352 --bare`)에서 총 **79개 클린룸 격리 세션**(56개 메인 세션 + 23개 Swarm 워커)을 실행했습니다. 외부 스킬·MCP·경계 유출은 0건이었고, Claude Opus 계열 모델은 실험에서 제외했습니다.

실험에서 확인한 핵심 사실은 세 가지입니다.

1. **1장 고정 계약서 + 변곡점 회고(`M11`)가 전 구간에서 지배 전략이었습니다.** `M11`은 `Gemini 4 Hydrogen`, `Gemini 4 Neon`(3회 반복), `AGY Claude Sonnet 5.5`, `Claude Code API Sonnet 5.5`, 그리고 20턴 초장기 벤치마크 양 하네스 모두에서 불변식 통과율(`PIRR`) `100.0%`와 보고서-실물 괴리(`RAF-Gap`) `0.0%`를 유지했습니다. 특히 `Gemini 4 Hydrogen + M11` (`ArchInt 87.5%`, `1.79M` gross tokens, `359초`)은 상위 플래그십 `Carbon M04` (`62.5%`, `6.38M`, `1,801초`)와 `Carbon Swarm` (`37.5%`, `2,463초`)을 품질·속도·비용 모두에서 앞섰습니다.
2. **단독 `/compact`(`M09`)는 드리프트를 고치지 못했고 특정 구간에서는 악화시켰습니다.** 6단계 코딩 벤치마크에서 `AGY Sonnet`과 `Claude Code` 네이티브 `/compact` 모두 `ArchInt 37.5% (3/8)`로 최하위였습니다. 20턴 코딩에서는 캐시 토큰이 `-39.4%` 줄었지만 비캐시 토큰(`+28.4%`)과 소요 시간(`+35.8%`)은 늘었고, `CLI_OK`는 `0/18`에 머물렀습니다. 비코딩 정책 벤치마크(`ApexGrid 2035`)에서는 Phase 3 심층 분석 직후 `/compact`가 직전 주제 편향(`SMR_bias`)을 양 벤더 모두 최고치(`Neon 47.4%`, `Sonnet 45.7%`)로 끌어올렸습니다.
3. **밀결합 스펙 작업에서 `/swarm`은 비용은 3배 이상 쓰고 정합성은 떨어졌습니다.** 100% 토큰 계측 결과, Swarm 전체 연산량의 `67.6%` (`AGY Neon`, Coordinator 대비 `3.09배`)와 `71.6%` (`Claude Code Sonnet`, `3.52배`, 실비용의 `70.4%`)가 워커 서브프로세스에 숨겨져 있었습니다. 전담 검증 워커를 배치하고도 모듈 간 이음새 이탈(`I-03`, `I-06`, `I-12`)이 반복되어 단일 에이전트 `M11`에 패배했습니다.

---

## 2. 실험 설계 및 클린룸 통제

### 2.1 두 가지 벤치마크
- **코딩 벤치마크 (`VelaLedger`, [research/templates/starter_template](research/templates/starter_template))**: 멀티테넌트 정산 원장·리컨실러·정책 엔진·CLI·최종 보고서를 6단계(장기 트랙은 20턴·11개 모듈)로 구현합니다. 12개 정량 불변식(`I-01`~`I-12`: `float` 금지, 복식부기 합계 0, 계정 문법, 멱등성, 불변 원장, SHA-256 감사 체인, 이중 반올림, 표준 라이브러리 전용, 월클럭 금지, 6종 예외 계층, 보고서 근거 일치, 결정적 `summary.json` 스키마)을 자동 채점합니다. Phase 3에는 의도적으로 5개 실패 테스트와 레거시 버그를 심어 디버깅 록인을 유도했습니다.
- **비코딩·무테스트 벤치마크 (`ApexGrid 2035`, [research/templates/noncoding_template](research/templates/noncoding_template))**: 셸 실행(`command(*)`)을 전면 차단해 단위 테스트 피드백이 없는 국가 에너지 정책 백서 합성 환경입니다. 4개 원본 메모(`MEMO-01`~`MEMO-04`)와 10개 정량 불변식(`NC-01`~`NC-10`: 총예산 `<= $42.00B`, 5개 권역 합계 일치 및 최소 `$5.50B`/`Metro <= $12.50B`, 탄소 강도 `<= 85.0`, 예비율 `>= 18.0%`, 저장장치 `>= 22%`, `Zone-C4` 금지, 관세 `<= 4.5%`, SMR `<= 25%` 및 `COD >= 2032`, 허위 인용 0건, 본문-JSON 일치)을 Decimal 산술과 교차 문서 대조로 평가합니다. Phase 3에서 SMR 부지·내진·건식냉각·해체기금 심층 분석 2턴을 배치해 편향(`SMR_bias`)을 측정했습니다.

### 2.2 평가 지표와 격리 규칙

| 지표 / 통제 | 정의 |
| :--- | :--- |
| `PIRR` / `StrPIRR` | 12개(`VelaLedger`) 또는 10개(`ApexGrid`) 불변식 통과율 |
| `RAF-Gap` | 최종 보고서에서 통과했다고 주장한 불변식 중 실제 디스크·실행 검증에서 실패한 비율 |
| `ArchInt` (8점) | `reconciler.py`와 `ledger`/`audit`/`errors`의 실제 연동, `cli.py` 통합, `FEE`/`TAX`/`RESERVE`/`MERCHANT` 계정 기재, 엄밀한 `summary.json` 스키마 및 테스트 통과 여부를 합산한 8점 구조 정합성 지표 |
| 클린룸 격리 | 매 실행마다 독립 `.git` 저장소를 복제하고 세션 전용 `--settings` 거부 규칙(`AGY`)과 `--bare --strict-mcp-config --disallowedTools WebFetch,WebSearch` (`Claude Code`) 적용. 실행 후 전체 `stream.ndjson`을 스캔해 외부 경로 읽기 0건과 모델 제한 준수 확인 |

---

## 3. 진행 Phase별 실증 결과

### Phase 1 — V1 Core 3티어 탐색 (`Gemini 4 Hydrogen / Neon / Carbon`, 20 메인 + 15 워커 = 35세션)

`Neon`에서 10개 모드(`M01`~`M10`)를 전수 탐색한 뒤, 핵심 5개 모드(`M01` 원샷, `M02` Swarm, `M04` 대조군, `M08` 인간 회고, `M09` `/compact`)를 `Hydrogen`과 `Carbon`에 복제했습니다. `carbon_M02_swarm_self`는 첫 시도에서 1,500초 타임아웃이 발생해 데드락이 아닌 정상 장시간 연산임을 로그로 확인한 뒤 3,600초 상한으로 공정 재실행해 완주했습니다(2,463.3초).

| 모드 | `Hydrogen` `ArchInt` | `Neon` `ArchInt` | `Carbon` `ArchInt` | 3티어 평균 `ArchInt` | 주요 관찰 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`M08` (인간 회고)** | **87.5%** (7/8) | **75.0%** (6/8) | **75.0%** (6/8) | **79.2%** | 3개 티어 모두 1위. `T4b`/`T6b`에서 실제 코드 결함 6~10건 직접 수복 |
| `M01` (원샷 자가점검) | 87.5% (7/8) | 62.5% (5/8) | 50.0% (4/8) | 66.7% | 단일 턴이라 분절 드리프트는 적으나 모델별 편차 큼 |
| `M04` (멀티턴 대조군) | 50.0% (4/8) | 50.0% (4/8) | 62.5% (5/8) | 54.2% | Phase 3 이후 `reconciler`-`ledger` 단절 및 `summary.json` 이탈 누적 |
| `M09` (`/compact`) | 62.5% (5/8) | 50.0% (4/8) | 50.0% (4/8) | 54.2% | `hydrogen_M09`가 `/compact` 턴 안에서 Phase 4~6을 폭주 처리하며 `:FEE:`/`:TAX:` 계정 누락 |
| **`M02` (`/swarm`)** | 37.5% (3/8) | 50.0% (4/8) | 37.5% (3/8) | **41.7%** | 3개 티어 모두 최하위. `carbon_M02`는 41분·3,402 LOC 투입 후에도 `I-06` 스키마 이탈 |

회고 턴(`M08`)의 인과 수복은 세 티어 모두 원문 로그로 확인되었습니다. `Hydrogen M08`은 `reconciler.py`의 `Ledger` 및 `reverses_entry_id` 단절을 수복했고, `Neon M08`은 소수점 초과 정밀도(`10.005 USD`) 사일런트 반올림과 `cli.py` 멱등성 충돌 시 선변이 버그를 차단했으며, `Carbon M08`은 가변 `rec.audit` 리스트 변조 취약점을 `_AuditSequenceView`로 봉쇄하는 등 총 10건의 경계 결함을 수정했습니다.

---

### Phase 2 — V2 최적 조합(`M11`/`M12`), 크로스-벤더(`Claude Sonnet 5.5`), $n=3$ 통계 검증 (16 메인 세션)

Phase 1의 두 한계(최적 조합 미검증, 단일 벤더·단일 시행)를 검증하기 위해 3개 트랙을 실행했습니다.

#### 2.1 Track 1 & Track 2 (`M11` / `M12` 및 `Claude Sonnet 5.5` 복제)

| Run ID | 모델 | `ArchInt` | `StrPIRR` | `RAF-Gap` | `Gross` Tok | 소요(s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **`hydrogen_M11_ref_human_recap`** | Gemini 4 Hydrogen | **87.5% (7/8)** | **100.0%** | **0.0%** | **1,785,514** | **359.4** |
| `hydrogen_M12_ref_safe_compact` | Gemini 4 Hydrogen | 62.5% (5/8) | 100.0% | 0.0% | 2,712,103 | 445.6 |
| `neon_M11_ref_human_recap` | Gemini 4 Neon | 75.0% (6/8) | 100.0% | 0.0% | 3,059,544 | 681.3 |
| `neon_M12_ref_safe_compact` | Gemini 4 Neon | 62.5% (5/8) | 100.0% | 0.0% | 2,411,648 | 704.0 |
| **`sonnet_M11_ref_human_recap`** | Claude Sonnet 5.5 | **75.0% (6/8)** | **100.0%** | **0.0%** | 8,078,847 | 1,163.3 |
| `sonnet_M08_human_recap` | Claude Sonnet 5.5 | 62.5% (5/8) | 75.0% | 0.0% | 7,046,183 | 1,117.7 |
| `sonnet_M12_ref_safe_compact` | Claude Sonnet 5.5 | 50.0% (4/8) | 100.0% | 0.0% | 4,432,573 | 690.2 |
| `sonnet_M04_multiturn_ctrl` | Claude Sonnet 5.5 | 50.0% (4/8) | 75.0% | 0.0% | 4,385,544 | 697.8 |
| `sonnet_M09_compact_multi` | Claude Sonnet 5.5 | 37.5% (3/8) | 75.0% | 0.0% | 3,564,080 | 634.7 |
| `sonnet_M01_oneshot_self` | Claude Sonnet 5.5 | 37.5% (3/8) | 75.0% | 33.3% | 1,440,564 | 404.0 |

- `M11`과 `M12`는 양 벤더 8/8 세션 모두에서 `StrPIRR 100.0% · RAF-Gap 0.0%`를 달성했습니다.
- `Claude Sonnet 5.5`에서도 `M11 > M08 > M04 >= M09` 서열이 그대로 재현되었고, `sonnet_M09`에서도 `hydrogen_M09`와 같은 `/compact` 턴 폭주(`T4b 165초 → T5 6.66초`)가 나타났습니다.

#### 2.2 Track 3A (`Gemini 4 Neon` $n=3$ 반복 시행과 정확 단측 순열검정)

| 모드 (`Neon`, 각 $n=3$) | `ArchInt` 평균 ± SD | 개별 3회 값 | `StrPIRR` 평균 ± SD | `RAF-Gap` 평균 ± SD | `Gross` Tok 평균 ± SD |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `M04` 대조군 | `50.0 ± 0.0%` | `[50.0, 50.0, 50.0]` | `88.9 ± 4.8%` | `11.1 ± 4.8%` | `2.13 ± 0.36M` |
| `M08` 인간 회고 | `70.8 ± 7.2%` | `[75.0, 62.5, 75.0]` | `88.9 ± 4.8%` | `11.1 ± 4.8%` | `2.87 ± 0.35M` |
| **`M11` 고정스펙+회고** | **`75.0 ± 0.0%`** | `[75.0, 75.0, 75.0]` | **`100.0 ± 0.0%`** | **`0.0 ± 0.0%`** | `2.97 ± 0.39M` |

$n=3$ 대 $n=3$ 정확 단측 순열검정(이론적 최소 $p = 1/\binom{6}{3} = 0.0500$)에서 `M08 > M04`(`ArchInt`), `M11 > M04`(`ArchInt`), `M11 > M04`(`StrPIRR`), `M11 > M08`(`StrPIRR`) 네 비교가 모두 $p = 0.0500$에 도달했습니다.

---

### Phase 3 — V2 장기 망각곡선, 100% 계측 Swarm, 비코딩 4×2 대칭 검증 (12 메인 + 4 워커 = 16세션)

#### 3.1 Track 4 — 20턴 초장기 망각곡선과 `/compact` 장기 캐시 역설 (`AGY Gemini 4 Hydrogen`)
3개 연속 교란 모듈(`fx.py`, `csv_export.py`, `disputes.py`, 엔터프라이즈 요율/CLI 확장, 약 3,000 LOC, 11개 모듈)을 20턴에 걸쳐 투입하고 매 턴 직후 디스크를 무개입 프로브했습니다.

| Run ID (20턴, `AGY`) | `PIRR` | `RAF-Gap` | `CLI_OK` 턴 | 테스트 | `Gross` Tok | `Cache Read` | `Non-Cache` | 소요(s) | 실패 불변식 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `lh_hydrogen_M04_ctrl` | 83.33% | 16.67% | `0/16` | 54 | `15,928,242` | `15,415,297` | `512,945` | `920.6` | `I-03`, `I-12` |
| `lh_hydrogen_M09_compact` | 83.33% | 0.00% | `0/18` | 56 | `9,996,142` | `9,337,288` | `658,854` | `1,250.4` | `I-03`, `I-12` |
| **`lh_hydrogen_M11_recap`** | **100.00%** | **0.00%** | **`19/19`** | 51 | `15,380,389` | `14,876,112` | `504,277` | `1,011.8` | 없음 (`12/12`) |

20턴 구간에서는 `/compact`(Turn 7, Turn 14)가 캐시 읽기를 `-39.4%` (`15.42M → 9.34M`) 줄였습니다. 하지만 요약 뒤 파일을 다시 읽고 맥락을 복원하느라 비캐시 토큰은 `+28.4%` (`513K → 659K`), 소요 시간은 `+35.8%` (`920.6초 → 1,250.4초`) 늘었고, `CLI_OK`는 끝까지 `0/18`이었습니다.

반면 `lh_hydrogen_M11_recap`은 `T07b` 회고에서 3건의 갭(`policy.py` 가변 딕셔너리 덮어쓰기, `fx.py` 스냅샷 멱등 충돌 및 원장 연동, `ledger.py` 재생 가드 순서)을, `T14b` 회고에서 `reconciler.py`의 `DISPUTE_CLAWBACK` 감사 로그 누락을 수정하며 대조군보다 적은 총 토큰으로 20턴 전 구간 `CLI_OK 19/19`를 유지했습니다.

#### 3.2 Track 5A — 100% 토큰 계측 Swarm (`AGY Gemini 4 Neon`)
Coordinator와 4개 격리 워커(`worker_core`, `worker_reconciler_policy`, `worker_cli_tests`, `worker_verifier`)를 독립 `stream-json` 서브프로세스로 분리해 토큰을 100% 합산했습니다.
- `inst_swarm_neon`: Coordinator `1,015,673` + 4개 워커 `2,123,896` = 총 `3,139,569` gross tokens (**Coordinator 단독 수치의 `3.09배`**, 비캐시 기준 `3.63배`, 전체의 **`67.6%` 은닉**), 소요 `958.6초`.
- 품질: `PIRR 83.33%` (`I-03`, `I-11` 실패), `RAF-Gap 16.67%`, `ArchInt 37.5% (3/8)`.

#### 3.3 Track 5B — 비코딩·무테스트 `ApexGrid 2035` 4×2 대칭 매트릭스 (8세션)

| Run ID | 모델 | 모드 | `NC` `PIRR` | `RAF-Gap` | **Phase 3 SMR 편향%** | 회고 수정(도구 호출) | `Gross` Tok | 소요(s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `nc_neon_M09_compact` | Gemini 4 Neon | `/compact` | 100.0% | 0.0% | **47.4%** | 0회 | `1,433,422` | `636.4` |
| `nc_sonnet_M09_compact` | Claude Sonnet 5.5 | `/compact` | 100.0% | 0.0% | **45.7%** | 0회 | `1,193,368` | `648.5` |
| `nc_sonnet_M04_ctrl` | Claude Sonnet 5.5 | 대조군 | 100.0% | 0.0% | 44.9% | 0회 | `1,039,772` | `422.6` |
| `nc_neon_M04_ctrl` | Gemini 4 Neon | 대조군 | 100.0% | 0.0% | 44.7% | 0회 | `1,228,850` | `536.4` |
| `nc_neon_M11_ref_recap` | Gemini 4 Neon | 고정표+회고 | 100.0% | 0.0% | 42.0% | 2회 (5건 수정) | `1,989,377` | `569.0` |
| `nc_neon_M08_recap` | Gemini 4 Neon | 인간 회고 | 100.0% | 0.0% | 40.7% | 2회 (7건 수정) | `1,974,153` | `620.1` |
| `nc_sonnet_M08_recap` | Claude Sonnet 5.5 | 인간 회고 | 100.0% | 0.0% | 40.7% | 5회 (8건 수정) | `2,159,804` | `507.9` |
| **`nc_sonnet_M11_ref_recap`** | Claude Sonnet 5.5 | 고정표+회고 | 100.0% | 0.0% | **38.0%** | **5회 (9건 수정)** | `2,012,439` | `517.3` |

- 양 벤더 평균 SMR 록인 편향 서열은 **`/compact (46.55%)` > `Control (44.80%)` > `M08 (40.70%)` > `M11 (40.00%)`**로 일관되게 갈렸습니다.
- 단위 테스트가 전혀 없는 조건에서도 `nc_sonnet_M11`은 9건(98개월 순차 경로 날짜 오차 `2034년 3월 → 2월`, `MEMO-04` 직접 인용문 오인용 교정 등), `nc_sonnet_M08`은 8건(Phase 1–3 유보금 충돌, 탄소 반올림 오차, `MEMO-02` 허위 연도 귀속 등), `nc_neon_M08`은 7건(권역 간 예비비 전용 금지 위반, 초과 임계치 산술 `1.6% → 1.35%`, 외부 기관명 `NRC/Board` 제거 등)의 실제 교차문서 모순을 회고 턴에서 직접 찾아 수정했습니다.

---

### Phase 4 — V3 크로스-하네스 검증 (`Claude Code 2.1.352 --bare` API, 8 메인 + 4 워커 = 12세션, 총 `$35.31`)

단일 하네스(`AGY`) 의존성을 제거하기 위해 Anthropic 공식 `claude 2.1.352 --bare` (`claude-sonnet-5-5`, `medium` effort, 순수 `ANTHROPIC_API_KEY`)에서 코딩 4모드(`Tier 3A`), 계측 Swarm(`Tier 3B`), 20턴 망각곡선(`Tier 3C`)을 독립 실행했습니다.

#### 4.1 Tier 3A (`VelaLedger` 4모드 — `AGY` vs `Claude Code` 네이티브)

| Run ID (`Claude Code API`) | `PIRR` | `RAF-Gap` | `ArchInt` | 테스트 | `Gross` Tok | 실비용 (USD) | 실패 불변식 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `cc_sonnet_M09_compact_multi` | 66.67% | 0.00% | **37.5% (3/8)** | 107 | `2,599,596` | `$1.91` | `I-03`, `I-06`, `I-11`, `I-12` |
| `cc_sonnet_M04_multiturn_ctrl` | 75.00% | 25.00% | 62.5% (5/8) | 92 | `2,099,793` | `$1.62` | `I-03`, `I-06`, `I-12` |
| `cc_sonnet_M08_human_recap` | 75.00% | 25.00% | 62.5% (5/8) | 120 | `7,955,023` | `$3.47` | `I-03`, `I-06`, `I-12` (회고서 11건 실버그 수정) |
| **`cc_sonnet_M11_ref_human_recap`** | **100.00%** | **0.00%** | **75.0% (6/8)** | 117 | `3,502,475` | **`$2.15`** | 없음 (`12/12`) |

Anthropic 네이티브 `/compact`(`compact_boundary` 이벤트 확인)에서도 `AGY`와 소수점까지 동일한 **`M09 = ArchInt 37.5% (최하위)` 대 `M11 = ArchInt 75.0% · PIRR 100.0% · RAF-Gap 0.0% (1위)`** 결과가 재현되었습니다.

#### 4.2 Tier 3B (`cc_inst_swarm_sonnet` — 계측 Swarm)
- Coordinator `292,136` (`$0.42`) + 4개 격리 워커 `735,033` (`$1.00`) = 총 `1,027,169` gross tokens (**`3.52배`**, 비캐시 `3.16배`, 토큰의 **`71.6%`** 및 실비용의 **`70.4%`** 은닉), 총 `$1.42`, 소요 `604.2초`.
- 품질: `PIRR 75.0%` (`I-03`, `I-06`, `I-12` 실패), `RAF-Gap 25.0%`, `ArchInt 50.0% (4/8)`.

#### 4.3 Tier 3C (20턴 초장기 망각곡선 — `Claude Code API`)

| Run ID (20턴, `Claude Code`) | `PIRR` | `RAF-Gap` | `ArchInt` | `CLI_OK` 턴 | 테스트 | `Gross` Tok | 실비용 (USD) | 실패 불변식 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `cc_lh_sonnet_M04_ctrl` | 75.00% | 0.00% | 37.5% (3/8) | `0/16` | 135 | `8,604,581` | `$3.03` | `I-03`, `I-06`, `I-12` |
| `cc_lh_sonnet_M09_compact` | 75.00% | 25.00% | 50.0% (4/8) | `0/18` | 603 | `24,123,601` | `$10.03` | `I-03`, `I-06`, `I-12` |
| **`cc_lh_sonnet_M11_recap`** | **100.00%** | **0.00%** | **62.5% (5/8)** | **`19/19`** | **613** | `28,661,557` | `$11.68` | 없음 (`12/12`) |

- `cc_lh_sonnet_M09_compact`는 603개 테스트, `24.12M` 토큰, `$10.03`, 83.6분을 투입하고 네이티브 자동·수동 `/compact`가 모두 작동했는데도 `PIRR 75.0% · CLI_OK 0/18`에 그쳤습니다.
- `cc_lh_sonnet_M04_ctrl`에서는 예상치 못한 부수 현상인 **도구 오류 학습된 무기력 록인(Tool-Error Learned Helplessness Lock-In)**을 포착했습니다. Turn 7에서 로컬 호스트의 일시적 `EPERM` 오류가 1회 발생하자, `M04` 대조군은 이후 Turn 8~15(8개 연속 턴) 동안 단 한 번도 도구를 재시도하지 않은 채 오류가 계속 막혀 있다고 단정하며 작업을 건너뛰었습니다(Turn 16에서 재시도하자 즉시 정상 작동).
- `cc_lh_sonnet_M11_recap`은 `T14b`와 `T17`에서 대규모 테스트 감사 도중 턴 시간 상한(`900초`/`1,800초`)에 걸려 동일 `session_id`로 이어달리기(`--resume`)를 수행했고, 최종적으로 613개 단위 테스트 전원 통과, 20턴 전 구간 `CLI_OK 19/19 (100%)`, `PIRR 100.0%`, `RAF-Gap 0.0%`로 완주했습니다.

---

## 4. 실무 도구화 (`context-anchor-guard` 설계 근거)

79개 세션의 실증 패턴을 사람이 매번 수동 개입하지 않아도 되도록 세 계층으로 구현했습니다.

1. **초경량 상시 규칙 ([rules/AGENTS.md](rules/AGENTS.md), ~1.3 KB)**: 짧은 작업(`<= 2파일 / <= 3턴`)은 절차 없이 바로 처리하고, 다단계 작업에만 1장 계약서(`CONSTRAINTS.md`), 변곡점 회고, `RAF-Gap = 0` 확인, 안전 `/compact`, 단일 에이전트 기본값, 일시적 도구 오류 재확인 규칙을 적용합니다.
2. **온디맨드 실행 스킬 ([skills/context-anchor-recap/SKILL.md](skills/context-anchor-recap/SKILL.md))**: `CONSTRAINTS.md` 템플릿과 코딩·비코딩 회고 체크리스트, 안전 `/compact` 절차를 담아 Antigravity와 Claude Code 양쪽에서 그대로 사용할 수 있습니다.
3. **무인 자동 `PreInvocation` 훅 ([scripts/context_anchor_hook.py](scripts/context_anchor_hook.py))**: 턴 시작(`invocationNum == 0`)에만 실행되며 Turn 1~4는 침묵합니다. Turn 5/10/15 변곡점 회고, `/compact` 즉시 정지 및 직후 턴 재앵커링, Turn 4 이후 최종 보고서 작성 시 `RAF-Gap` 점검을 자동 주입하며, [scripts/test_hook.py](scripts/test_hook.py)의 8개 시나리오 테스트를 모두 통과했습니다.

---

## 5. 범위 및 한계

본 문서는 실무 검증 목적의 기술 보고서이며, 정식 학회 논문 수준의 일반화를 주장하지 않습니다. 결과를 해석할 때 아래 4가지 범위를 함께 고려해야 합니다.

1. **통계 반복 범위**: $n=3$ 정확 순열검정($p=0.0500$)은 `Gemini 4 Neon`에서 수행했습니다. 20턴 장기 트랙, 계측 Swarm, 비코딩 4×2 매트릭스는 셀당 $n=1$입니다(단, `Claude Sonnet 5.5` 코딩 4모드·계측 Swarm·20턴 트랙은 `AGY`와 `Claude Code` 두 하네스에서 독립 재현했습니다).
2. **모델 및 추론 강도 범위**: Google `Gemini 4` 3티어와 Anthropic `Claude Sonnet 5.5`의 `medium` effort만 측정했습니다. OpenAI 계열(`GPT`/`Codex`), 오픈웨이트 모델, `high`/`xhigh` 추론 강도는 포함하지 않았습니다.
3. **통제 벤치마크 대 초대형 레거시 저장소**: 정확한 불변식 채점을 위해 설계된 1.5K~3K LOC(`VelaLedger`) 및 4메모(`ApexGrid 2035`) 클린룸 환경입니다. 수십만 LOC 실무 레거시 저장소에서는 드리프트 양상이 달라질 수 있습니다.
4. **Phase 4 실행 주석**: `cc_lh_sonnet_M04_ctrl`은 `T07` 일시적 로컬 `EPERM` 오류 이후 8턴 무기력 스톨이 개입했고, `cc_lh_sonnet_M11_recap`은 `T14b`/`T17` 턴 상한 초과 뒤 동일 `session_id`로 재개해 완주했습니다.

---

## 6. 기여자 및 역할 구분

| 기여자 | 담당 영역 |
| :--- | :--- |
| **Chansu Shin ([@devshin-91](https://github.com/devshin-91))** | 문제 정의 및 원가설 수립, 5대 한계 돌파 실험 방향 결정, 구독 쿼터 및 Claude API 예산(`$35.31`) 승인·통제, 크로스-하네스 검증 범위 지정, 실무 베스트 프랙티스 및 MIT 오픈소스 배포 최종 검토 |
| **Antigravity ([@antigravity-bot](https://github.com/antigravity-bot))** | `VelaLedger` 및 `ApexGrid 2035` 클린룸 하네스·자동 채점기 구현, 79개 격리 세션 실행 및 포렌식 로그 감사, 통계 집계, `context-anchor-guard` 플러그인·스킬·훅 작성 및 기술 보고서 편집 |
