---
title: adr-0002-copilot-quota-fallback-and-review-separation
description: GitHub Copilot 할당량 소진·장애 시 단계적 폴백(고위험 경로 사람 해소 · 저위험 경로 독립 읽기 전용 리뷰어 검증) 및 review_on_push 비활성화 결정 기록
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

# ADR-0002: Copilot 할당량 소진·장애 폴백 정책 및 `review_on_push: false` 전환

<!-- [왜] 2026-12-19 실전 검증에서 review_on_push: true 재검토 도중 Copilot 월간 프리미엄 요청 할당량이 소진되었고, 폴백 규약이 없으면 작성 에이전트의 자가 스레드 해소로 작성-검토 분리가 무너진다. -->
<!-- [동작] 엄격 보호(Strict)·표준 보호(Standard) 저장소 규칙 집합의 review_on_push를 false로 전환하고, 폴백 시 0단계 결정적 CI 상시 차단, 고위험 경로 사람 수동 해소(Fail-Closed), 저위험 경로 독립 읽기 전용 리뷰어 대조(Fail-Open)를 강제한다. -->
<!-- [확인] rulesets/catalog.json, tests/test_sync_github_governance.py, scripts/sync_github_governance.py --audit 통과 및 원격 규칙 집합 파라미터 실측으로 검증한다. -->
<!-- [한계] 고위험 경로 폴백 시 사람의 수동 스레드 해소가 1회 필요하며, review_on_push: false 전환에 따라 엄격 보호 저장소의 유효 지적 수정 뒤 자동 댓글 해소는 동작하지 않는다. -->

- **상태**: `Accepted`
- **결정일**: `2026-12-19`
- **결정자**: `coralstay` (구현·감사: `ai-antigravity`)
- **관련 보호 수준**: `엄격 보호 (Strict, 2곳)` · `표준 보호 (Standard, 8곳)`
- **부분 개정 대상**: [`ADR-0001`](0001-github-standard-governance-and-tradeoffs.md) `T1`의 `review_on_push` 값 (`true → false`) 및 재평가 조건 #4 적용

---

## 1. 왜 필요한가 (Why · 실측 문제와 배경)

1. **할당량 소진 실측 (`ADR-0001` 재평가 조건 #4 발동)**:
   - `2026-12-19` `settlebook#44`, `pdf-flow-server#40`, `pg-orm-boundary-lab#12` 초안 병합 요청(Draft Pull Request)에 수정 커밋을 푸시한 직후, `review_on_push: true`에 의해 자동 호출된 재검토 3건 모두에서 GitHub Copilot이 `insufficient remaining quota` 오류를 반환했습니다.
2. **비대칭 장애 동작과 작성-검토 분리 붕괴 위험**:
   - 최초 리뷰 자체가 할당량 소진·장애(`HTTP 429`/`503`)로 실패하면 인라인 스레드가 `0`건이므로 `required_review_thread_resolution: true`에서도 리뷰 없이 통과(`Fail-Open`)합니다.
   - 반대로 1차 인라인 지적이 열린 상태에서 수정 커밋 재검토가 실패하면 `엄격 보호 (Strict)` 저장소는 자동 병합이 정지(`Fail-Closed`)됩니다. 이때 코드를 작성한 에이전트가 스스로 스레드를 해소(`resolveReviewThread`)하면 작성자와 검토자가 동일해져 통제 의미가 사라집니다.
   - 반대로 모든 저위험 문서·테스트 변경까지 사람에게 수동 전수 검토를 강제하면 1인 개발 속도가 크게 저하됩니다.

---

## 2. 어떻게 동작하는가 (How · 4단계 단계적 폴백 및 규칙 집합 변경)

### 확정안 (A안: 위험도 차등 폴백 + `review_on_push: false`)

1. **저장소 규칙 집합 변경 (`review_on_push: false`)**:
   - `엄격 보호 (Strict, 2곳)`와 `표준 보호 (Standard, 8곳)`의 `copilot_code_review` 규칙에서 `review_draft_pull_requests: true`는 유지하되 **`review_on_push: false`** 로 전환합니다.
   - 병합 요청 생성(초안) 시 최초 1회만 Copilot 자동 리뷰를 소모해 월간 프리미엄 요청 소진을 절반 이하로 줄입니다.
2. **4단계 단계적 성능 저하(`Graceful Degradation`) 폴백 사다리**:
   - **0단계 — 결정적 지속적 통합(Continuous Integration)**: 단위·통합·변이 테스트, `ArchUnit`, `SonarQube`, `Gitleaks`, `Trivy`, `Checkov`, `Infracost`, `docsync`, `source-header`는 할당량과 무관하게 항상 **차단(`Fail-Closed`)** 합니다.
   - **1단계 — GitHub Copilot 1차 리뷰**: 정상 시 초안 병합 요청 최초 1회 검토.
   - **2단계 — 독립 컨텍스트 읽기 전용 리뷰어 에이전트 (저위험 경로 폴백)**: Copilot이 할당량 소진·장애로 응답하지 못하거나 `review_on_push: false`로 재검토가 생략된 경우, **코드를 작성한 에이전트 세션과 분리된 읽기 전용 독립 리뷰어**가 수정 커밋과 1차 지적의 실제 반영 여부를 대조해 근거를 남긴 뒤 스레드를 해소합니다.
   - **3단계 — 사람 직접 검토 및 스레드 해소 (고위험 경로 한정 `Fail-Closed`)**: 아래 고위험 경로(`rulesets/catalog.json`의 `fallback_policy.high_risk_globs`)가 1개라도 포함된 변경에서는 **작성 에이전트와 2차 에이전트 모두 미해소 스레드를 닫을 수 없으며, 반드시 사람이 직접 diff를 확인하고 `Resolve conversation`을 수행**합니다.
     - 보안·인증·인가: `**/security/**`, `**/auth/**`, `**/rls/**`, `**/*Security*`, `**/*Feature*`
     - 금액·원장·데이터베이스 마이그레이션: `**/db/migration/**`, `**/alembic/**`, `**/*.sql`
     - 클라우드 과금·인프라·배포·워크플로·규칙 정본: `infra/**`, `deploy/**`, `.github/workflows/**`, `rulesets/**`
3. **작성 에이전트 자가 해소 금지 불변식**:
   - `fallback_policy.forbid_author_self_resolve: true`를 정본으로 선언해 코드를 작성한 세션이 자기 수정 커밋에 대한 리뷰 스레드를 직접 해소하지 못하게 규정합니다.

### 검토 후 기각한 대안

- **B안 (전면 사람 폴백 · 엄격 `Fail-Closed`)**: 할당량 소진 기간 전체에 걸쳐 문서·오타·단위 테스트 변경까지 사람이 수동 diff 검토해야 하므로 1인 작업 병목이 과도해 기각.
- **C안 (결정적 지속적 통합 전용 · 전면 `Fail-Open`)**: 정적 검사·테스트가 잡지 못하는 보안·비용·문서-코드 불일치 결함이 고위험 경로에 그대로 병합될 위험이 있어 기각.

---

## 3. 무엇으로 확인하는가 (Verify · 판정 기준)

- `python3 -m unittest discover -s tests -v`: `Strict`·`Standard` 규칙 집합 페이로드의 `review_on_push: False` · `review_draft_pull_requests: True` 및 `fallback_policy` 스키마 검증 통과.
- `python3 scripts/sync_github_governance.py --apply-rulesets --execute` 실행 후 `python3 scripts/sync_github_governance.py --audit`에서 `checked=39 drift_repos=0 excluded=4` 확인.
- 고위험 경로 변경 병합 요청에서 Copilot 할당량 소진·지적 발생 시 에이전트가 스레드 자동 해소를 수행하지 않고 사람 검토 요청을 출력하는지 운영 점검.

---

## 4. 어디까지이고 대가·한계는 무엇인가 (Limit & Trade-off)

- **자동 댓글 해소 포기**: `review_on_push: false`이므로 `엄격 보호 (Strict)` 저장소에서 Copilot 인라인 지적이 나오면 수정 커밋 푸시 후 자동 닫힘이 일어나지 않고, 고위험 경로는 사람·저위험 경로는 독립 리뷰어 에이전트의 명시적 스레드 해소 단계가 1회 추가됩니다.
- **최초 실패 탐지 경계**: 최초 Copilot 리뷰가 할당량 소진으로 인라인 스레드 없이 실패하면 GitHub 규칙 집합 자체는 차단하지 않으므로, 고위험 경로 변경 시에는 작성자가 Copilot 오류 댓글 여부를 확인하고 3단계 사람 검토를 거쳐야 합니다.
- **규약 기반 강제**: 작성 에이전트 자가 해소 금지 및 고위험 경로 분기는 GitHub 서버 규칙이 아니라 저장소 운영 규약([`CONTRIBUTING.md`](../../CONTRIBUTING.md))과 [`rulesets/catalog.json`](../../rulesets/catalog.json) 정책 선언으로 통제합니다.

---

## 5. 재평가 조건 (Re-evaluation Triggers)

1. **Copilot 요금제·할당량 확대 또는 조직 풀링 전환**: 월간 프리미엄 요청 한도가 충분해지면 `엄격 보호 (Strict)`(`settlebook`, `pdf-flow-server`)에 한해 `review_on_push: true` 재활성화를 검토합니다.
2. **GitHub Actions 기반 고위험 경로 자동 게이트 필요 시**: 고위험 경로 변경 + Copilot 할당량 오류 조합을 자동으로 차단·라벨링(`copilot-review-degraded`)하는 워크플로가 필요해지면 `ADR-0003`으로 추가합니다.
