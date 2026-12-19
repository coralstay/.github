---
title: adr-0001-github-standard-governance-and-tradeoffs
description: coralstay 43개 저장소의 GitHub 공식 표준 거버넌스(Rulesets · Copilot Code Review · Auto-Merge · 보안 위생) 전환 및 5대 트레이드오프(T1~T5) 확정 기록
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

# ADR-0001: GitHub 공식 표준 거버넌스 전환 및 5대 트레이드오프(`T1`~`T5`) 확정

<!-- [왜] 2026-12-19 원격 42개 저장소 감사에서 드러난 구 브랜치 보호·자동 병합·Copilot 코드 리뷰 간 불일치와 과잉 중복을 GitHub 표준으로 정리하고, 향후 정책 변경을 위한 기준선을 남긴다. -->
<!-- [동작] 3단계 보호 수준(엄격 보호 Strict · 표준 보호 Standard · 기본 위생 Baseline) 규칙 집합 전환(T1), 주간 Copilot 워크플로 수동화(T2), 경로별 Copilot 지침 분리(T3), 관리자 우회 비허용(T4), 전 저장소 보안·병합 위생 표준화(T5)를 선언한다. -->
<!-- [확인] 2026-12-19 개인 계정 공개 저장소 API 실측(copilot_code_review 허용 확인)과 scripts/sync_github_governance.py --audit 전수 대조로 검증한다. -->
<!-- [한계] 개인 계정(GitHub Free) 제약으로 조직 전용 병합 대기열(Merge Queue)과 비공개 저장소 규칙 집합은 제외하며, 계정 전역 Copilot 설정은 웹 UI에서 별도 조정이 필요하다. -->

- **상태**: `Partially Amended` (`review_on_push` 및 폴백 정책은 [`ADR-0002`](0002-copilot-quota-fallback-and-review-separation.md)로 개정)
- **결정일**: `2026-12-19`
- **결정자**: `coralstay` (구현·감사: `ai-antigravity`)
- **적용 범위**: `coralstay` 계정 `antigravity` 담당 저장소 (`39`곳: 공개 `37`곳 + 비공개 `2`곳). `claude` 담당 `1`곳과 `repos.tsv` 미등록 `3`곳 제외.

---

## 1. 왜 필요한가 (Why · 실측 기준선과 문제)

`2026-12-19` 원격 `42`개 저장소(본 저장소 생성 전)를 GitHub REST API와 로컬 `.github/` 스캔으로 전수 감사한 결과 다음 공백과 충돌이 확인되었습니다.

1. **Copilot 코드 리뷰와 자동 병합(Auto-Merge)의 경합·무시**:
   - `copilot-pull-request-reviewer`는 `COMMENTED` 상태로만 검토를 남기며, 보호 저장소 `6`곳 전체에서 `required_conversation_resolution`이 꺼져 있었습니다(`0/6`).
   - 지속적 통합(Continuous Integration)이 9초 만에 끝나는 `coralstay/coralstay#23`은 Copilot 검토 완료 전에 자동 병합되었고, `coralstay/pdf-flow-server#39`는 Copilot이 유효한 `.legacy` 잔여 링크를 지적(`Changes recommended`)했음에도 그대로 자동 병합되었습니다.
2. **구 브랜치 보호 규칙(Classic Branch Protection) 고착과 저장소 규칙 집합(Repository Rulesets) 부재 (`0/42`)**:
   - 보호 저장소 `6`곳만 구 브랜치 보호 규칙을 쓰고 있었고 저장소 규칙 집합은 `0`곳이었습니다.
   - 구 브랜치 보호 규칙에는 Copilot 자동 리뷰 규칙 항목이 없어 계정 전역 Copilot 설정에만 의존했고, 그 결과 순수 마크다운 저장소(`coralstay`)까지 리뷰가 돌아 오탐(`Backlog.md`)과 월간 프리미엄 요청 한도가 소모되었습니다.
3. **경로별 Copilot 지침(`.github/instructions/*.instructions.md`) 부재 (`0/42`) 및 주간 배치 중복**:
   - `settlebook`, `pdf-flow-server`, `pg-orm-boundary-lab` 3곳만 단일 `.github/copilot-instructions.md` 끝에 제외 경로를 산문으로 적어 두어 대형 언어 모델(Large Language Model)이 무시할 여지가 있었습니다.
   - `settlebook`과 `pdf-flow-server`의 `weekly-copilot-review.yml`은 매주 월요일 커스텀 명령줄 도구(`@github/copilot@1.0.125`)로 사후 리뷰 문서를 별도 병합 요청으로 열어 네이티브 병합 요청 리뷰와 역할이 중복되었습니다.
4. **기본 위생 및 보호 불일치**:
   - `allow_update_branch` `0/42` (`strict: true` 저장소에서 웹 원클릭 분기 최신화 불가).
   - `.github/pull_request_template.md` `0/42`.
   - `secret_scanning` · `secret_scanning_push_protection` `20/42`, `dependabot_security_updates` `2/42`.
   - `pg-orm-boundary-lab`만 `enforce_admins=False`, `dev-toolchain`은 `allow_squash_merge=False`, 주요 공개 도구 저장소(`enclave-ssh-queue`, `ebpf-wire-to-code-tracer`, `docsync`, `dev-toolchain`) 보호 규칙 부재.

---

## 2. 어떻게 동작하는가 (How · 5대 트레이드오프 확정안)

### T1. 구 브랜치 보호 → 3단계 보호 수준(`Strict` · `Standard` · `Baseline`) 저장소 규칙 집합(Repository Rulesets) 전환 및 단일화

- **확정(A안)**:
  - 기존 구 브랜치 보호 `6`곳을 저장소 규칙 집합으로 이전하고, 규칙 집합 활성화 확인 직후 구 브랜치 보호 규칙을 삭제해 이중 공존을 없앱니다.
  - 저장소를 보호 강도에 따라 3단계로 분리합니다(전체 목록은 [`../TIERS_AND_INVENTORY.md`](../TIERS_AND_INVENTORY.md) 및 [`../../rulesets/catalog.json`](../../rulesets/catalog.json)).
    - **엄격 보호 (`Strict`, `2`곳: `settlebook`, `pdf-flow-server`)**: `deletion`, `non_fast_forward`, `required_linear_history`, `required_signatures`, `required_status_checks`(`strict: true`, `integration_id: 15368`), `pull_request`(`required_approving_review_count: 0`, `required_review_thread_resolution: true`, `allowed_merge_methods: ["squash"]`), `copilot_code_review`(`review_draft_pull_requests: true`, `review_on_push`는 `ADR-0002`로 `false` 개정).
    - **표준 보호 (`Standard`, `8`곳: `pg-orm-boundary-lab`, `canary-rollout-lab`, `pdf-flow-markdown`, `enclave-ssh-queue`, `ebpf-wire-to-code-tracer`, `docsync`, `dev-toolchain`, `.github`)**: 엄격 보호와 동일한 무결성·스쿼시·Copilot 자동 리뷰 규칙을 적용하되 `required_review_thread_resolution: false`로 두어 오탐 차단 마찰을 줄입니다. `paths:` 필터가 걸린 `dev-toolchain/e2e-verify.yml`과 릴리스 전용 `ebpf-wire-to-code-tracer/release.yml`은 무한 대기 방지를 위해 필수 상태 검사 목록에서 제외합니다.
    - **기본 위생 (`Baseline`, `27`곳)**: 프로필 허브 `coralstay` 1곳만 최소 보호 규칙 집합(`Baseline Protected`: `Verify Hub Integrity & Unit Tests` 필수 검사, 규칙 집합 `copilot_code_review` 미적용, 대화 해소 미적용)을 두고, 나머지 `26`곳은 직접 `main` 푸시를 유지한 채 기본 위생 설정만 적용합니다.
- **권장 작업 절차 (GitHub 공식 흐름)**:
  - `엄격 보호 (Strict)` · `표준 보호 (Standard)` 저장소에서는 병합 요청을 **초안 병합 요청(Draft Pull Request)** 으로 먼저 열어 Copilot 1차 검토를 받고, 유효 지적은 텍스트 답글 대신 **수정 커밋 푸시**로 반영한 뒤 `Ready for Review` 및 자동 병합을 실행합니다.
  - 계정 전역 Copilot 자동 리뷰(`Settings > Copilot > Code review`) 해제 여부는 전 저장소 리뷰 활용을 위해 사용자 결정으로 **보류(현행 유지)** 합니다.

### T2. 주간 커스텀 Copilot 워크플로(`weekly-copilot-review.yml`) 수동 감사 전용화

- **확정(A안)**: `settlebook`과 `pdf-flow-server`의 `.github/workflows/weekly-copilot-review.yml`에서 매주 월요일 `schedule` 트리거를 제거하고 `workflow_dispatch`(수동 감사 전용)만 유지합니다.
- **이유**: 일상 코드 리뷰는 병합 전 GitHub 네이티브 Copilot 코드 리뷰로 일원화하고, 전체 스냅샷 아카이브가 필요할 때만 수동 실행해 주간 봇 병합 요청 피로와 프리미엄 요청 중복 소모를 줄입니다.

### T3. 경로별 Copilot 지침(`.github/instructions/*.instructions.md`) 도입

- **확정(A안)**: `settlebook`, `pdf-flow-server`, `pg-orm-boundary-lab`에 GitHub 공식 경로별 지침 파일(`.github/instructions/*.instructions.md` + `applyTo` 글롭)을 추가해 백엔드·인프라·문서/리포트 경로의 리뷰 기준을 분리합니다.
- `source-header` 도구와의 프론트매터 충돌을 피하기 위해 각 저장소의 `.source-header.json` 제외 목록에 `.github/instructions/**` 및 `.github/pull_request_template.md`를 명시합니다.

### T4. 관리자 우회(Bypass Actors) 비허용 유지

- **확정(A안)**: 모든 저장소 규칙 집합에서 `bypass_actors: []`로 설정해 구 `enforce_admins: true`와 동일하게 관리자·에이전트 모두 같은 결정적 게이트를 통과하게 합니다(`pg-orm-boundary-lab`의 기존 `enforce_admins: false` 불일치도 해소).

### T5. 전 저장소 기본 위생 일괄 표준화 및 계정 특수 저장소(`coralstay/.github`) 신설

- **확정(A안)**:
  - GitHub 공식 특수 저장소 **`coralstay/.github`**(로컬: `dev-tools/github-governance`)를 생성해 계정 전역 기본 파일(`SECURITY.md`, `CONTRIBUTING.md`, `pull_request_template.md`), 본 ADR 원장, 선언적 규칙 정본(`rulesets/catalog.json`), 감사·동기화 스크립트를 관리합니다.
  - 전 공개 `antigravity` 저장소(`37`곳)에 `allow_update_branch=true`, `secret_scanning=enabled`, `secret_scanning_push_protection=enabled`, `allow_squash_merge=true`를 적용하고, `엄격 보호 (Strict)` · `표준 보호 (Standard)` 저장소에는 `dependabot_security_updates`를 활성화합니다.
  - `pdf-flow-server`의 `README.md` 잔여 `.legacy` 링크 1건과 `copilot-instructions.md` 내 구칭(`media-orchestrator`)을 정리합니다.

### 검토 후 기각한 대안

- **커스텀 명령줄 리뷰 게이트(`dev-toolchain pr merge --require-copilot`) 추가**: GitHub 서버 측 저장소 규칙 집합의 `required_review_thread_resolution`과 중복되므로 기각. `dev-toolchain pr`은 다중 저장소 조회(`list`)와 표준 `--auto` 트리거(`merge`) 역할로만 유지.
- **1인 저장소 `required_approving_review_count >= 1` 및 `CODEOWNERS` 승인 강제**: GitHub 정책상 병합 요청 작성자는 자기 요청을 승인할 수 없어 매번 우회가 필요하므로 기각.
- **병합 대기열(Merge Queue)**: GitHub 조직(Organization) 전용 기능으로 개인 계정에서 지원되지 않아 제외.

---

## 3. 무엇으로 확인하는가 (Verify · 판정 기준)

1. **개인 계정 규칙 집합 API 실측 (`2026-12-19` 통과)**:
   - `coralstay/.github` 대상 `POST /repos/coralstay/.github/rulesets` 호출 시 `copilot_code_review`(`review_on_push: true`, `review_draft_pull_requests: true`) 및 `pull_request`(`required_review_thread_resolution: true`, `allowed_merge_methods: ["squash"]`)가 종료 코드 `0`으로 정상 생성됨을 확인.
2. **단위 테스트 및 정적 검사**:
   - `python3 -m unittest discover -s tests -v` 통과(규칙 페이로드 생성, `claude`·미등록 저장소 수정 차단 가드, 드리프트 판정).
   - `~/githubs/bin/source-header lint --strict .` 및 `~/githubs/bin/docsync check --strict .` 통과.
3. **원격 전수 드리프트 감사**:
   - `python3 scripts/sync_github_governance.py --audit` 실행 시 대상 `39`개 저장소 드리프트 `0`건, 구 브랜치 보호 잔존 `0`건, `claude`·미등록 `4`개 저장소 무변경 확인.
4. **실전 병합 요청 검증**:
   - `엄격 보호 (Strict)`(`settlebook`, `pdf-flow-server`) 병합 요청에서 초안 리뷰 → 수정/해소 → 자동 병합 동작과 개인 계정 `coralstay/.github/pull_request_template.md` 상속 여부를 실측하고 결과를 본 문서 하단 실측 로그에 기록.

---

## 4. 어디까지이고 대가·한계는 무엇인가 (Limit & Trade-off)

- **작업 단계 증가**: `표준 보호 (Standard)` 저장소(`enclave-ssh-queue`, `ebpf-wire-to-code-tracer`, `docsync`, `dev-toolchain`, `.github`)도 이제 `main` 직접 푸시 대신 단기 분기 → 병합 요청 절차를 거쳐야 합니다.
- **오탐 수동 해소 비용**: `엄격 보호 (Strict)`(`settlebook`, `pdf-flow-server`)는 `required_review_thread_resolution: true` + `bypass_actors: []`이므로 Copilot이 오탐 인라인 댓글을 남기면 자동 병합이 멈추고 웹 화면에서 `Resolve conversation`을 1회 클릭해야 합니다.
- **주간 봇 병합 요청과의 상호작용**: `엄격 보호 (Strict)`의 `weekly-report`, `weekly-ops-report`, `dependabot` 병합 요청에 Copilot이 기본 모델 판단으로 인라인 댓글을 달면 동일하게 수동 해소가 필요할 수 있습니다.
- **프리미엄 요청 한도**: `엄격 보호 (Strict)` · `표준 보호 (Standard)` `10`개 저장소의 규칙 집합 `copilot_code_review`는 작성자의 Copilot Pro 월간 프리미엄 요청 한도를 소모합니다.
- **수동 유지 항목**: `weekly-copilot-review.yml`을 수동 전용으로 남겼으므로 수동 실행 시 `COPILOT_GITHUB_TOKEN` 만료 갱신 책임이 남습니다. 또한 개인 계정 전역 Copilot 설정 토글은 API로 바꿀 수 없어 사용자가 웹 설정에서 확인해야 합니다.

---

## 5. 재평가 조건 (Re-evaluation Triggers · 언제 이 결정을 바꿀 것인가)

아래 상황 중 하나가 발생하면 [`TEMPLATE.md`](TEMPLATE.md)로 후속 ADR(`ADR-0002` 이후)을 작성해 본 결정을 갱신합니다.

1. **협업자 추가 또는 GitHub 조직(Organization) 이전**: 외부 리뷰어가 합류하거나 조직 계정으로 이전할 경우 `required_approving_review_count >= 1`, `CODEOWNERS` 승인 강제, **병합 대기열(Merge Queue)** 도입을 검토합니다.
2. **엄격 보호 오탐 차단 빈도 과다**: `엄격 보호 (Strict)`에서 주간 봇 병합 요청이나 일반 변경에 Copilot 오탐 스레드 차단이 반복되어 운영 마찰이 크면 `T1`의 `required_review_thread_resolution` 완화 또는 `T4`의 관리자 우회(`bypass_actors`) 허용으로 전환합니다.
3. **표준 보호 병합 요청 마찰 과다**: `표준 보호 (Standard)`(`docsync`, `dev-toolchain` 등)에서 소규모 패치마다 병합 요청을 여는 비용이 실익을 넘으면 해당 저장소를 `기본 위생 (Baseline)`으로 하향 조정합니다.
4. **Copilot 프리미엄 요청 한도 압박**: 월간 요청 한도가 부족해지면 `표준 보호 (Standard)` 또는 전체 규칙 집합의 `review_on_push`를 끄거나 `엄격 보호 (Strict)`에만 `copilot_code_review`를 유지합니다. *(2026-12-19 `ADR-0002`로 발동·적용 완료)*
5. **수동 주간 Copilot 리뷰 미사용 지속**: `weekly-copilot-review.yml`을 90일 이상 수동 실행하지 않으면 워크플로와 관련 스크립트를 완전 제거합니다.

---

## 6. 적용 실측 로그 (`2026-12-19`)

- **신규 저장소 및 초기 CI**: `coralstay/.github`(`8a0a65e`) 생성·푸시 완료, 최초 GitHub Actions 실행(`50494499337`) `success`, `dev-tools/dev-toolchain`(`ea31e4a`) `workspace/repos.tsv` 등록 완료.
- **기본 파일 상속 실측**: `GET /repos/coralstay/docsync/community/profile` 조회에서 `pull_request_template`이 `https://api.github.com/repos/coralstay/.github/contents/pull_request_template.md`로 자동 상속됨을 실측(`health_percentage=85`). 개별 저장소 중복 복사 생략.
- **위생 일괄 적용 (`T5`)**: `scripts/sync_github_governance.py --apply-hygiene --execute` 실행 결과 관리 대상 `39/39` 저장소 `OK`(`claude` 담당 `1`곳 · 미등록 `3`곳 미변경).
- **저장소 규칙 집합 전환 (`T1`, `T4`)**: 구 브랜치 보호 `6`곳(`settlebook`, `pdf-flow-server`, `pg-orm-boundary-lab`, `canary-rollout-lab`, `pdf-flow-markdown`, `coralstay`)을 `coralstay-main-standard` 저장소 규칙 집합으로 이전하고 구 브랜치 보호 제거(`0`건 잔존). `표준 보호 (Standard)` 저장소 `5`곳(`enclave-ssh-queue`, `docsync`, `ebpf-wire-to-code-tracer`, `dev-toolchain`, `.github`) 규칙 집합 신규 적용.
- **실전 초안 병합 요청(Draft Pull Request) 검증**:
  - `coralstay#24`(`Baseline Protected` 프로필): 새 규칙 집합 아래 자동 병합 완료. 타임라인에서 개인 계정 전역 Copilot 설정에 의한 리뷰 요청이 확인되었으며, 전역 설정 해제는 사용자 결정으로 보류(전 저장소 활용 유지).
  - `settlebook#44`, `pdf-flow-server#40`, `pg-orm-boundary-lab#12`(`Strict` · `Standard` 초안 병합 요청): 규칙 집합 `copilot_code_review`(`review_draft_pull_requests: true`)가 초안 상태에서 자동 기동되어 유효 지적 총 `8`건(`excludeAgent: "cloud-agent"` 규격 오류, `weekly-copilot-review.yml` `PR_BODY` 문구, 운영 문서 구칭·정기 실행 잔존, `references/**` 제외 정합)을 병합 전에 포착. 수정 커밋 재푸시 시 할당량 소진 실측을 계기로 [`ADR-0002`](0002-copilot-quota-fallback-and-review-separation.md) 채택.
