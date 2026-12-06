# 📚 CKL 이론 (Closed-Loop Knowledge Lexicon)

<p align="center">
  <strong>로컬 <code>Qwen4</code> 코딩 수준을 끌어올리는 CKD 기반 폐쇄 루프 그래프 언어 사전 아키텍처</strong><br>
  <em><a href="https://axnli.com">AXNli Inc.</a>가 공개하는 <a href="https://github.com/kokogo100/CKD-Architecture">CKD 이론</a> 확장 오픈 아키텍처 설계도</em>
</p>

<p align="center">
  <a href="./README.md"><img src="https://img.shields.io/badge/Language-English-0ea5e9?style=for-the-badge" alt="English"></a>
  <a href="./README.ko.md"><img src="https://img.shields.io/badge/언어-한국어_(Korean)-10b981?style=for-the-badge" alt="Korean"></a>
  <a href="https://github.com/kokogo100/CKD-Architecture"><img src="https://img.shields.io/badge/기반_이론-CKD_Architecture-6366f1?style=for-the-badge" alt="CKD Architecture"></a>
  <a href="./benchmarks/PROTOCOL.md"><img src="https://img.shields.io/badge/상태-참고_설계_v1.0_(벤치마크_예정)-f59e0b?style=for-the-badge" alt="Reference Blueprint v1.0"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748b?style=for-the-badge" alt="MIT License"></a>
</p>

---

> 🌐 **English documentation is available in [README.md](./README.md).**

> [!IMPORTANT]
> **이 저장소가 제공하는 것 — 그리고 제공하지 않는 것**
> * **이 문서는 반드시 따라야 하는 표준 규격이 아니라, 하나의 참고 예시 설계(`v1.0`)입니다.** 카드 항목, 그래프 연결, 스크립트는 각자의 개발 환경과 스택에 맞게 자유롭게 바꿔 쓰시면 됩니다.
> * **거대한 사전 DB 완성품을 대신 긁어서 배포하지 않습니다.** 언어·라이브러리 버전은 매달 바뀌고 개발자마다 쓰는 스택이 다르기 때문입니다. 로컬 자가 구축 방식은 내 프로젝트 버전에 맞춰 유지하면서도 제3자 문서 재배포·저작권 부담을 줄여 줍니다.
> * **정직한 검증 상태 표기:** 저장소에 포함된 **Python 3.13 / Rust 2024 샘플 카드 9장**은 모두 **`tier: spec_example`**(예시용 샘플 카드)로 표기되어 있으며, 실제 로컬 툴체인으로 코드 실행 검증만 마친 상태입니다(아직 로컬 모델 CKD 변형 문제 루프를 거친 카드가 아닙니다). `docs-mcp-server` 통문서 RAG 대비 `Qwen4` 코딩 정확도·속도 비교 역시 **아직 실측 전의 가설**이며, 로컬 벤치마크 완료 후 `v1.1`에 공개합니다 ([benchmarks/PROTOCOL.md](./benchmarks/PROTOCOL.md)).

---

## 1. 목적: 최신 로컬 `Qwen4`의 코딩 수준을 어떻게 끌어올릴 것인가?

2026년 12월 4일 알리바바가 첫 오픈웨이트 Qwen 4 모델인 **`Qwen/Qwen4-35B-A3B`**(Apache-2.0, 총 35B / **토큰당 활성 파라미터 3B** Sparse MoE, 네이티브 1M 컨텍스트)를 공개하면서, 개인 맥·로컬 워크스테이션에서도 빠른 로컬 코딩 에이전트를 돌리는 시대가 열렸습니다.

실전 코딩에서 기초 문법(`for`, `if`, 클래스) 외에 활성 파라미터 3B급 로컬 모델에서 자주 반복되는 대표적인 오류 유형은 다음 두 가지입니다.

1. **없는 함수·시그니처 지어내기:** 존재하지 않는 메서드 이름, 틀린 인자 모양, 바뀐 import 경로를 그럴듯하게 생성.
2. **옛 버전 문법 & 언어 함정:** Python 3.12부터 사용 중단 예고(deprecated)된 `datetime.datetime.utcnow()`, Rust 2024에서 `unsafe`로 바뀐 `std::env::set_var()`, 가변 기본 인자(`B006`), 소유권 이동 오류(`E0382`) 등에서 반복 실수.

### "`Qwen4-35B-A3B`는 1M(100만) 컨텍스트인데, 왜 문서를 압축하나요?"

가장 먼저 나올 합리적인 의문입니다. 핵심 논점 두 가지와 반증 기준은 다음과 같습니다.

1. **3B 활성 파라미터의 신호 대 잡음비(SNR):** 1M 토큰을 입력으로 *받을 수 있다*고 해서 3B 활성 파라미터가 수만 토큰짜리 서론·튜토리얼·역사 설명 속에서 정확한 시그니처와 폐기 규칙에 균일하게 주의를 집중할 수 있는 것은 아닙니다. 원문 문서의 상당 부분은 모델이 이미 아는 기초 설명(잡음)입니다.
2. **로컬 Prefill 및 KV 캐시 지연:** 로컬 통합 메모리(맥 등) 환경에서 매 턴 방대한 원문 문서 조각을 주입하면 KV 캐시 점유와 첫 토큰 지연(Prefill Latency)이 크게 늘어납니다.
3. **반증 가능성 명시 (`benchmarks/PROTOCOL.md`와 동일 기준):** 이 역시 **검증해야 할 가설**입니다. 분리된 미공개 평가(Holdout Set)에서 다음 중 **하나라도** 발생하면 해당 모델·언어 쌍에 대해 CKL 가설은 **기각**됩니다: (a) `CKL (Arm B)`가 **Pass@1+Hook** 정확도에서 `docs-mcp-server`를 이기지 못하거나, (b) 주입 토큰 수·지연 시간의 실질적 절감에 실패하거나, (c) 증류 세트 대비 미공개 평가에서 성능이 기준선으로 무너지는 경우(과적합).

---

## 2. 선행 연구 및 투명한 출처 표기

**`CKL`(Closed-Loop Knowledge Lexicon)**은 그래프 메모리나 위키링크, 린터 규칙을 새로 발명했다고 주장하지 않습니다. 기존 오픈소스 생태계의 검증된 요소들과 AXNli의 선행 **`CKD` 이론**을 결합해 **컴파일러 검증 기반의 로컬 코딩 지식 증류 파이프라인**으로 재구성한 아키텍처입니다.

| 선행 작업 | 라이선스 / 출처 | CKL이 차용한 아이디어 (코드 복제 없음) |
| :--- | :--- | :--- |
| **[AXNli `CKD-Architecture`](https://github.com/kokogo100/CKD-Architecture)** | MIT (AXNli Inc.) | 망분리 삼중 역할 분리(`C` 설계·감독, `A` 작업자, `B` 격리 심사관) 및 폐쇄 루프 지식 증류(Closed-Loop Knowledge Distillation). |
| **[`zzet/gortex`](https://github.com/zzet/gortex)** | Apache-2.0 | 코딩 에이전트용 영구 "점과 선" 지식 그래프 압축 발상 (**아이디어만 참고, 코드 미사용**). |
| **Karpathy LLM Wiki & [`obsidianmd/obsidian-skills`](https://github.com/obsidianmd/obsidian-skills)** | 공개 패턴 / MIT | 1줄 목차(`index.md`)와 `[[wikilinks]]` 기반의 사람·AI 공용 마크다운 볼트 구조. |
| **[`ruff`](https://github.com/astral-sh/ruff), [`clippy`](https://github.com/rust-lang/rust-clippy), Python · Rust 공식 문서** | MIT / Apache-2.0 / PSF-2.0 | LLM 없이 버전 변경·심볼·컴파일러 에러 등 상당 부분을 기계적으로 채우는 **Tier 1** 결정적 원재료(업그레이드 린터 규칙, `rustc --explain` 에러 코드, 공식 심볼). |
| **[`docs-mcp-server`](https://github.com/arabold/docs-mcp-server)** | MIT | CKL 압축 사전의 효과를 정직하게 비교할 오프라인 통문서 RAG 대조군. |

---

## 3. 핵심 아키텍처 (모델 독립적 역할 구조 + 2026년 12월 참고 조합)

특정 모델이 세대교체되더라도 이론이 낡지 않도록, CKL 본문의 핵심 구조는 **역할(Role)**로만 정의합니다.

* **`고급 설계자 (C, Frontier Architect)`**: 카드 규격을 관리하고, 로컬 모델의 실패 유형을 분류하며, 새 카드 설계·기존 카드 개정 지침을 내립니다.
* **`로컬 학생·작업자 (A, Local Student)`**: 코딩 실력을 끌어올릴 대상 로컬 모델입니다. **(1) 실제 오답 발생기(무슨 카드가 필요한지 발견)**, **(2) 저비용 카드 초안 작성자**, **(3) 카드 효과 검증 피실험자**의 세 역할을 동시에 수행합니다.
* **`망분리 고급 심사관 (B, Air-Gapped Verifier)` + 결정적 툴체인 게이트**: `C`와 **대화 기록을 전혀 공유하지 않는 독립 세션**에서 작동합니다. 원문 출처 일치 여부를 확인하고, 실제 컴파일러·인터프리터로 코드를 실행하며, **미공개 변형 문제(`X'`)**로 `A`를 재시험해 최종 합격(`PASS`) 여부를 판정합니다.

### 참고 모델 조합 프로필 (2026년 12월 기준 예시)

`C`와 `B`가 반드시 특정 한 회사의 유료 AI일 필요는 없습니다. 사용자가 보유한 고급 유료 모델(**Gemini 4 Neon**, **Claude Fable 5.2**, **Claude Opus 5.5** 등)과 로컬 모델(**`Qwen4-35B-A3B`** 등)을 자유롭게 조합할 수 있습니다.

| 프로필 | `C` (고급 설계자) | `B` (망분리 심사관) | `A` (로컬 학생) | 필수 안전장치 |
| :--- | :--- | :--- | :--- | :--- |
| **프로필 1: 교차 벤더 망분리 *(권장)*** | 예: `Gemini 4 Neon` *(또는 `Claude Fable 5.2`)* | 예: `Claude Fable 5.2 / Opus 5.5` *(또는 `Gemini 4 Neon`)* | `Qwen4-35B-A3B` (로컬) | 동일 모델 편향(상관 맹점) 위험을 크게 낮춤 + 실제 컴파일러/린터 실행 게이트. |
| **프로필 2: 단일 유료 모델 실용형** | 예: `Claude Fable 5.2 / Opus 5.5` *(또는 `Gemini 4 Neon`)* | 동일 계열 모델을 **완전 격리된 새 세션**으로 호출 | `Qwen4-35B-A3B` (로컬) | **결정적 툴체인 실행 게이트 필수** (`python -W error`, `ruff`, `rustc --edition 2024`, `clippy`) + 미공개 변형 문제 `X'` 검증 (예: **Herdr CKD** 같은 삼중 검증 오케스트레이터에 맞춰 구성 가능). |

> **API 비용 통제 원칙 (전수 증류 금지):** 린터·컴파일러·공식 심볼에서 뽑을 수 있는 결정적 항목(Tier 1)은 **LLM 0토큰 무료 스크립트**로 생성합니다. 고급 유료 AI(`C`, `B`)는 **오직 로컬 `A`가 실제로 틀린 항목에 대해서만 1회 호출**해 영구 카드로 증류합니다.

---

## 4. 2등급 출처 모델과 4점 × 4선 그래프 구조

### 4.1 엄격한 구분: "카드의 출처 일치" ≠ "AI 오류 0%"

CKL은 **"카드 자체의 사실성"**과 **"로컬 AI의 출력 오류율"**을 섞어 쓰지 않습니다.

| 출처 등급 (Tier) | 생성 방식 | 보장되는 것 | 벤치마크로 재야 하는 것 |
| :--- | :--- | :--- | :--- |
| **`tier1_mechanical`** | 공식 심볼 색인, `ruff`, `clippy`, `rustc --explain`에서 프로그램으로 직접 추출. | **출처 일치 카드:** 카드 내용이 공식 원문·린터 규칙과 일치함. | 카드를 본 로컬 모델(`A`)이 실제로 오류를 얼마나 줄이는지는 측정값으로 확인. |
| **`tier2_ckd_verified`** | 흩어진 언어 함정과 정석 예제를 CKD 루프(`C → A → B`)로 증류. | **실행·출처 검증 카드:** `source_url`·`source_license` 명시 + 타깃 버전 컴파일러/인터프리터 통과(`exit 0`) + 미공개 변형 문제 `X'` 통과. | 언어 버전업 시 자동 재실행 검증을 돌려 깨진 카드는 즉시 `STALE` 격리. |
| **`spec_example`** | 규격 시연용으로 직접 작성한 샘플 카드 (`target_tier`에 실전 적용 시 목표 등급 표기). | **툴체인 실행 검증 샘플:** 카드 내 코드가 실제 컴파일러/인터프리터에서 통과함. | 자동 추출 파이프라인이나 실제 로컬 모델 CKD 변형 문제 루프는 아직 거치지 않음. |

### 4.2 그래프 토폴로지: 4개 점(Node) × 4개 선(Edge)

```mermaid
flowchart LR
    Delta["Delta 카드<br/>(폐기·버전 변경)<br/>예: DTZ003, Rust 2024 set_var"] -->|"REPLACED_BY"| Symbol["Symbol 카드<br/>(정확한 시그니처·import)<br/>예: datetime.now(UTC)"]
    Delta -->|"FIX_WITH"| Idiom["Idiom 카드<br/>(실행 검증된 최소 정석)<br/>타깃 툴체인 통과 코드"]
    Symbol -->|"GOTCHA"| Gotcha["Gotcha 카드<br/>(컴파일러 에러·함정)<br/>예: B006, E0382"]
    Gotcha -->|"FIX_WITH"| Idiom
    Idiom -->|"REQUIRES"| Symbol
```

* **버전 봉투(Version Envelope) 필수 규칙:** 모든 카드는 `lang`, `min_ver`, `max_ver`, `verified_compiler`, `verified_at`을 반드시 포함해야 합니다. 버전 없는 카드는 오래되면 없는 것보다 더 해로우므로 컴파일러가 즉시 거부합니다.
* **이중 저장 포맷:** 사람과 AI가 함께 읽고 고치는 마크다운(`examples/index.md` + `[[wikilinks]]`)을 Zero-GPU 오프라인 단일 **SQLite FTS5 + 그래프 팩**(`ckl_pack.sqlite`)으로 결정적 컴파일.
* **토큰 폭발 방지 하드 캡(설계 목표 상한):**
  * **카드 1장 상한:** `<= 250 est. tokens`
  * **기본 그래프 탐색 깊이:** 최대 `1-Hop`
  * **1회 조회 주입 상한:** 최대 `3~5장`, 총 `<= 800 est. tokens`

---

## 5. 이중 트리거 검색과 5단계 진짜 폐쇄 루프(Closed-Loop)

단순한 사전 스킬은 두 가지 함정에 빠지기 쉽습니다.
1. **모르는 걸 모르는 문제(검색 누락):** 로컬 학생 모델(`A`)이 옛 문법을 자신 있게 써 버리면 사전을 아예 검색하지 않습니다.
2. **일회성 파이프라인 고착:** 카드를 줬는데도 `A`가 계속 틀릴 때 그 실패가 카드를 고치는 과정으로 되돌아가지 않으면 "폐쇄 루프"가 아닙니다.

CKL은 **이중 트리거(사전 조회 + 에러 자동 훅)**와 **5단계 폐쇄 루프**로 이를 해결합니다.

```mermaid
flowchart TD
    S1["1단계: 기계 추출 뼈대 (Tier 1, LLM 0토큰)<br/>ruff / clippy / rustc / 공식 심볼 색인"] --> Vault["버전 필터링 CKL 팩<br/>(마크다운 [[wikilinks]] + SQLite FTS5)"]
    Vault --> Run["로컬 학생 A<br/>1. 사전 조회 (1줄 목차 -> 1-Hop <= 800 tok)<br/>2. 사후 에러 자동 훅 (ruff/rustc 에러코드 -> 자동 카드 주입)"]
    Run --> Gate{"실제 툴체인 검사<br/>(python / ruff / rustc / clippy)"}
    Gate -->|"PASS"| Done["검증된 로컬 코드 출력"]
    Gate -->|"FAIL (새 오답 또는 기존 카드 효과 부족)"| S2["2 & 5단계: 실패 로그 수집<br/>오답 및 카드 미작동 기록을 C로 역순환"]
    S2 --> S3["3단계: 고급 설계자 C<br/>새 카드 설계 또는 기존 카드 개정·분할·별칭 보강"]
    S3 --> Draft["A가 초압축 카드 초안 작성 (<= 250 tok)"]
    Draft --> S4["4단계: 망분리 심사관 B + 툴체인 게이트<br/>1. 출처 대조  2. 코드 실행  3. 미공개 변형 문제 X' 재시험"]
    S4 -->|"REJECT"| S3
    S4 -->|"PASS (active 승격)"| Vault
```

1. **1단계 — 무료 기계 추출(`Tier 1`, LLM 0토큰):** `ruff`, `clippy`, `rustc --explain`, 공식 심볼 색인에서 뼈대를 먼저 생성.
2. **2단계 — 오답 기반 포착(`A`):** 로컬 `A`가 실제 작업이나 평가에서 틀린 지점만 수집.
3. **3단계 — 온디맨드 증류(`C` → `A`):** `C`가 범위를 지정하고 `A`(또는 `C`)가 `<= 250 토큰` 이내의 버전 명시 카드 초안 작성.
4. **4단계 — 망분리 검증 & 변형 문제 전이 시험(`B` + 툴체인 게이트):**
   * 격리 세션 `B`가 원문 출처와 대조.
   * 정석 예제를 실제 `python -W error` / `ruff` / `rustc --edition 2024 -D warnings`로 실행 통과 확인.
   * **과적합(답안지 베끼기) 방지:** 카드 제작에 쓴 원본 문제 `X`가 아니라, **같은 개념을 다른 변수·시나리오로 바꾼 미공개 변형 문제 `X'`**로 `A`를 재시험해 통과할 때만 `active` 승격.
5. **5단계 — 실전 오답 역순환(`A` → `C` 개정 루프):**
   * **사후 에러 자동 훅:** `A`가 사전 조회를 건너뛰었더라도 `ruff`/`rustc`가 에러 코드(`DTZ003`, `B006`, `E0133`, `E0382`)를 뱉는 즉시 연결된 `FIX_WITH` 카드를 자동 주입.
   * **루프 닫기:** 활성 카드를 주입했는데도 `A`가 여전히 틀리거나, 별칭 누락으로 검색에 실패한 기록은 자동으로 `C`로 되돌아가 카드 분할·별칭(`aliases`) 보강·예제 개선 후 4단계를 다시 거칩니다.

---

## 6. 로컬 실행 가능한 레퍼런스 데모 (Python 3.13 & Rust 2024 실검증 완료)

설계도만 두지 않고, 누구나 로컬에서 바로 검증하고 따라 해 볼 수 있도록 **상호 연결된 `spec_example` 샘플 카드 9장**(Python 3.13 5장 + Rust 2024 4장, 유효 엣지 12개, 끊어진 링크 0개)과 **외부 패키지 0개짜리 Python 표준 라이브러리 스크립트 2개**를 함께 수록했습니다.

```text
CKL-Architecture/
├── README.md                  # 영문 아키텍처 본문
├── README.ko.md               # 국문 아키텍처 본문 (현재 문서)
├── spec/CARD_SCHEMA.md        # 4점×4선 참고 스키마, 출처 등급, 버전 필수, 5단계 루프
├── benchmarks/PROTOCOL.md     # docs-mcp-server 대비 반증 가능 벤치마크 규격
├── examples/
│   ├── index.md               # 자동 생성된 1단계 1줄 목차 (LLM Wiki 스타일)
│   ├── python-3.13/           # 실검증된 Python 3.13 카드 5장 (Symbol, Delta, Gotcha, Idiom)
│   └── rust-2024/             # 실검증된 Rust 2024 카드 4장 (Delta, Gotcha, Idiom)
└── scripts/
    ├── build_ckl_demo.py      # 스키마 검사기 + index.md 생성 + SQLite FTS5 팩 빌드 + ruff 추출기
    └── verify_examples.py     # 모든 긍정(정석)·부정(오답) 카드 스니펫을 실제 툴체인으로 실행 검증
```

### 빠른 실행

```bash
# 1. 모든 카드 검증(필수 버전, 토큰 상한, 끊어진 [[링크]] 0개) + 오프라인 SQLite FTS5 팩 빌드
python scripts/build_ckl_demo.py build

# 2. 실제 Python 3.13, ruff, rustc --edition 2024로 모든 샘플 카드 코드 실행 검증
#    (정석 코드 통과 + 피해야 할 코드가 실제 명시한 에러 코드를 발생시키는지까지 동시 검증)
python scripts/verify_examples.py

# 3. 사후 린터 자동 훅 시뮬레이션 (DTZ003 -> 1-Hop FIX_WITH 카드 조회)
python scripts/build_ckl_demo.py query --trigger DTZ003 --lang python --ver 3.13

# 4. Rust 2024 컴파일러 자동 훅 시뮬레이션 (E0133 unsafe set_var -> 자식 프로세스용 Command::env)
python scripts/build_ckl_demo.py query --trigger E0133 --lang rust --ver 2024

# 5. 로컬 ruff에서 LLM 0토큰으로 Tier 1 카드 뼈대 직접 추출 데모
python scripts/build_ckl_demo.py extract-ruff UP017
```

### 실제 툴체인 검증 결과 (`2026-12-06` 스냅샷)

로컬 **`Python 3.13.14`**, **`ruff 0.12.1`**, **`rustc 1.92.0 (edition 2024)`** 환경에서 9장 전수 검증 통과:

* **카드 실행 검증 `9 / 9` PASS:** 정석 코드 5건(`python -W error` + `ruff` 무경고, 또는 `rustc --edition 2024 -D warnings` + 바이너리 실행 통과) 및 오답 예시 4건(실제 `DTZ003`, `B006`, `E0133`, `E0382` 에러 발생 확인).
* `DTZ003` 트리거 조회: **연결 카드 3장 (`~385 est. tokens`, 1-Hop)** — 800토큰 상한 내 응답.
* `E0133` 트리거 조회: **연결 카드 2장 (`~330 est. tokens`, 1-Hop)** — `Command::env` 해결책이 자식 프로세스 전용임을 명시.

---

## 7. 나만의 `Qwen4` 스킬 직접 만들기 (4단계 DIY 가이드)

1. **언어 1개 · 정확한 버전 1개부터 작게 시작:** `Python 3.13` 또는 `Rust 2024` 하나만 먼저 잡습니다.
2. **Tier 1 뼈대 무료 추출:** `ruff`, `clippy`, `rustc --explain`, 공식 심볼 색인에서 LLM 호출 없이 기본 카드를 생성합니다.
3. **로컬 `Qwen4` 실전 오답 노트 수집:** 먼저 `docs-mcp-server` 같은 오프라인 기준선 또는 실제 코딩 작업에서 **`Qwen4-35B-A3B`가 실제로 틀리는 패턴**을 기록합니다.
4. **오답 항목만 CKD 루프로 증류:** 기록된 오답만 `C/B`(Gemini 4 Neon, Claude Fable 5.2 / Opus 5.5 등) + `A`(Qwen4-35B-A3B) + 컴파일러 실행 게이트로 통과시켜 내 로컬 SQLite FTS5 스킬 팩에 영구 저장합니다.

> **다른 오픈소스·오픈웨이트 AI 모델에도 적용 가능:** 이 문서에서는 최신 오픈웨이트 모델인 `Qwen4-35B-A3B`를 대표 예시로 들었지만, CKL은 특정 모델에 종속되지 않는 도구형 설계입니다. **Llama, DeepSeek, Gemma, Mistral 등 다른 오픈소스·오픈웨이트 로컬 AI 모델에도 똑같이 도구처럼 붙여**, 실전 코딩 개발 수준을 조금이라도 끌어올리는 보조 수단으로 응용해 보실 수 있습니다.

---

## 8. 로드맵 및 반증 계획

* **`v1.0` (현재):** 참고 아키텍처 이론서, 참고 카드 스키마, 실제 툴체인 검증 완료 샘플 카드 9장, 무의존성 데모 빌드/검증 스크립트, 반증 가능 벤치마크 규격 공개.
* **`v1.1` (실측 업데이트 예정):** 로컬 **`Qwen4-35B-A3B`** 환경에서 `Baseline 0 (문서 없음)` vs `Baseline 1 (docs-mcp-server)` vs `CKL` 비교 실측 수치(Pass@1, Pass@1+Hook, 주입 토큰 수, 지연 시간, 증류 비용) 공개.

---

## 9. 인용, 문의 및 라이선스

**CKL 이론**을 인용하거나 구현하실 경우 선행 `CKD` 이론과 함께 아래와 같이 출처를 밝혀 주세요.

```bibtex
@misc{axnli2026ckl,
  title  = {{CKL} Architecture: Closed-Loop Knowledge Lexicons for Boosting Local {Qwen4} Coding Accuracy via {CKD} Distillation},
  author = {{AXNli Inc.}},
  year   = {2026},
  url    = {https://github.com/kokogo100/CKL-Architecture}
}
```

* **원저 및 설계:** **[AXNli Inc.](https://axnli.com)** (`axnli2026@gmail.com`)
* **AXNli 공개 이론 시리즈:** [`CKN`](https://github.com/kokogo100/CKN-Architecture) · [`CKD`](https://github.com/kokogo100/CKD-Architecture) · [`CKS`](https://github.com/kokogo100/CKS-Architecture) · [`CKU`](https://github.com/kokogo100/CKU-Architecture) · [`CKP`](https://github.com/kokogo100/CKP-Architecture) · [`OSH`](https://github.com/kokogo100/OSH-Architecture)
* **라이선스:** [MIT License](./LICENSE) (© 2026 AXNli Inc.)
