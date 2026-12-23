---
title: adr-0003-daily-profile-hub-metrics-auto-sync
description: 프로필 통합 검증 허브·docsync 실측 수치의 일일 자동 동기화·자동 병합 전환 및 coralstay/.github 일일 워크플로 감사 등록 결정 기록
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-23'
updated_date: '2026-12-23'
---

# ADR-0003: 프로필 통합 검증 허브 일일 자동 동기화 및 계정 자동화 원장 등록

<!-- [왜] 프로필 검증 허브(weekly-hub.yml)가 매주 월요일 수동 병합에 머물러 하위 저장소(settlebook 등) 병합 후 최대 6일간 실측 수치 불일치가 발생했고, 계정 거버넌스(.github)에 자동 동기화 워크플로 원장과 상시 감사가 없었다. -->
<!-- [동작] coralstay/coralstay의 weekly-hub.yml을 매일 10:00 KST·repository_dispatch·자동 스쿼시 병합으로 전환하고, rulesets/catalog.json의 automated_sync_workflows 원장과 coralstay/.github의 daily-automation-audit.yml(매일 10:30 KST)로 활성 상태와 크론 정합성을 매일 검증한다. -->
<!-- [확인] coralstay/coralstay#76·#77 무인 자동 병합 실측, python3 -m unittest discover -s tests -v, python3 scripts/sync_github_governance.py --audit-workflows 및 daily-automation-audit.yml 실행으로 검증한다. -->
<!-- [한계] 하위 서비스 저장소(settlebook·pdf-flow-server)의 전체 9계층 리포트 재생성(weekly-report.yml)은 실행 시간(15~30분)을 고려해 월요일 09:00 KST 주기를 유지하며, 크로스 저장소 즉시 디스패치 토큰은 비밀키 확산 방지를 위해 도입하지 않는다. -->

- **상태**: `Accepted`
- **결정일**: `2026-12-23`
- **결정자**: `coralstay` (구현·감사: `ai-antigravity`)
- **관련 보호 수준**: `기본 위생 · 최소 보호 (Baseline Protected: coralstay)` · `표준 보호 (Standard: .github)` · `엄격 보호 (Strict: settlebook, pdf-flow-server)`
- **대체 대상**: 없음 (기존 `ADR-0001`·`ADR-0002`와 보완 관계)

---

## 1. 왜 필요한가 (Why · 문제와 배경)

1. **실측 수치 최대 6일 지연**:
   - `2026-12-23` 기준 `settlebook` `origin/main`은 `JUnit 494/494`, `ArchUnit 43/43`, `JaCoCo 91.9%`, `PIT 82.43%`, `Vitest 294/294`였으나, `coralstay/coralstay` 대문은 매주 월요일 10:00 KST(`cron: "0 1 * * 1"`)에만 도는 `weekly-hub.yml`과 수동 병합 구조 때문에 `JUnit 287/287` 구버전 수치로 남아 있었습니다.
   - 매일 11:00 KST에 실행되는 `sync-profile-metrics.yml`은 GraphQL 통계·공개 저장소 디렉터리만 동기화하고 하위 12개 저장소의 `docsync` 실측 수치는 수집하지 않습니다.
2. **계정 거버넌스 정본(`.github`) 내 자동화 가시성 공백**:
   - `coralstay/.github`의 `rulesets/catalog.json`과 `docs/TIERS_AND_INVENTORY.md`는 브랜치 보호·위생 설정만 추적할 뿐, 어느 저장소에 어떤 수치 동기화 스크립트가 어떤 주기로 GitHub Actions에서 자동 실행 중인지 단일 원장으로 관리하지 않았습니다.

---

## 2. 어떻게 동작하는가 (How · 일일 자동 동기화 및 원장 감사 체계)

### 확정안 (A안: 일일 10:00 KST 자동 동기화·자동 병합 + `.github` 일일 공개 워크플로 감사)

1. **`coralstay/coralstay` 일일 통합 허브 자동 동기화 (`weekly-hub.yml`)**:
   - 스케줄을 매주 월요일에서 **매일 10:00 KST (`cron: "0 1 * * *"`)** 으로 전환하고, 수동·외부 즉시 호출용 **`repository_dispatch` (`downstream-metrics-updated`)** 트리거를 추가합니다.
   - 하위 12개 공개 저장소의 `origin/main`을 `shallow clone`해 `docsync hub --git-show`, `scripts/build_verification_hub.py`, `scripts/fetch_github_metrics.py`, `scripts/render_hero_svg.py`와 18종 단위 테스트를 모두 통과한 경우에만 서명 커밋 병합 요청(`chore/weekly-verification-hub`)을 열고 **`gh pr merge --auto --squash --delete-branch`**로 자동 병합합니다.
   - 기존 `sync-profile-metrics.yml`(매일 11:00 KST)은 `chore/weekly-verification-hub` 병합 요청이 열려 있으면 자동 대기하므로 병합 충돌이 발생하지 않습니다.
2. **`coralstay/.github` 기계 판독 자동화 원장 (`rulesets/catalog.json`) 등록**:
   - `rulesets/catalog.json`에 `automated_sync_workflows` 배열을 신설해 계정 내 자동 수치·리포트·감사 워크플로 5종(`coralstay` 2종, `.github` 1종, `settlebook` 1종, `pdf-flow-server` 1종)의 경로, UTC/KST 크론, 실행 스크립트, 자동 병합 여부를 단일 정본으로 선언합니다.
3. **`coralstay/.github` 일일 공개 워크플로 감사 (`daily-automation-audit.yml`)**:
   - 매일 10:30 KST (`cron: "30 1 * * *"`, `coralstay/coralstay` 10:00 KST 동기화 30분 후)에 최소 권한(`contents: read`, 추가 비밀키 `0`개)으로 `python3 scripts/sync_github_governance.py --audit-workflows`를 실행합니다.
   - 각 등록 저장소의 공개 GitHub Actions 워크플로 상태(`state == "active"`), `main` 브랜치 커밋 `cron` 일치 여부, 자동 병합 대상의 `--auto --squash --delete-branch` 포함 여부를 매일 자동 검증합니다.

### 검토 후 기각한 대안

- **B안 (하위 12개 저장소마다 크로스 저장소 Personal Access Token을 배포해 병합 즉시 `repository_dispatch` 자동 발송)**:
  - 12개 저장소에 장기 권한 토큰을 분산 저장해야 하므로 비밀키 관리·회전·유출 반경이 과도하게 커져 기각했습니다. 대신 추가 비밀키 없이 매일 10:00 KST 자동 동기화와 필요 시 수동 `gh api repos/coralstay/coralstay/dispatches` 호출을 조합합니다.
- **C안 (`settlebook`·`pdf-flow-server`의 9계층 전체 리포트 `weekly-report.yml`까지 매일 자동 실행)**:
  - Java 25·Testcontainers·PIT 변이 테스트 전체 스위트는 1회당 15~30분이 소요되며, 일반 코드 병합 요청 단계에서 이미 `docsync`와 검증 리포트를 갱신해 병합하므로 주간 월요일 09:00 KST 기준선 재실행으로 충분해 기각했습니다.

---

## 3. 무엇으로 확인하는가 (Verify · 판정 기준)

- **`coralstay/coralstay` 실동작 검증 (`2026-12-23` 통과)**:
  - `coralstay/coralstay#76` 병합 후 `weekly-hub.yml` 원격 실행(`runs/51280906822`, 27초 `success`)에서 `app/coralstay-weekly-pr-bot`이 `coralstay/coralstay#77`을 생성·자동 병합 활성화하고 `ci/Verify Hub Integrity & Unit Tests` 통과 직후 `main` 무인 스쿼시 병합(`0dfc86b`) 완료 확인.
- **`coralstay/.github` 오프라인·원격 검증**:
  - `python3 -B -m unittest discover -s tests -v`: `automated_sync_workflows` 스키마 검증, 제외 저장소 차단, 비활성·크론 불일치·자동 병합 누락 탐지 단위 테스트 통과.
  - `python3 scripts/sync_github_governance.py --audit-workflows`: 등록 5개 워크플로 `active` 및 `cron` 일치(`drift_workflows=0`) 확인.
  - `~/githubs/bin/actionlint .github/workflows/*.yml`, `~/githubs/bin/source-header lint --strict .`, `~/githubs/bin/docsync check --strict .` 통과.

---

## 4. 어디까지이고 대가·한계는 무엇인가 (Limit & Trade-off)

- **최대 24시간 반영 지연**: 하위 저장소 병합 직후 즉시 푸시하지 않는 경우, 프로필 대문 자동 동기화는 다음 10:00 KST 주기에 반영됩니다(즉시 반영이 필요하면 `gh workflow run weekly-hub.yml --repo coralstay/coralstay` 또는 `repository_dispatch`로 수동 트리거 가능).
- **공개 워크플로 범위 한정**: `daily-automation-audit.yml`은 추가 비밀키 없이 기본 읽기 전용 `GITHUB_TOKEN`만 사용하므로 공개 저장소의 워크플로 상태와 `cron` 일치만 감사하며, 비공개 저장소 및 타 저장소 Rulesets 설정 감사(`--audit`)는 기존대로 로컬 운영 명령으로 유지합니다.
- **기존 파일명 호환 유지**: `coralstay/coralstay`의 `weekly-hub.yml` 파일명과 분기명 `chore/weekly-verification-hub`는 `sync-profile-metrics.yml`의 충돌 방지 가드 호환성을 위해 유지하며, 실제 스케줄은 매일 10:00 KST(`0 1 * * *`)로 동작합니다.

---

## 5. 재평가 조건 (Re-evaluation Triggers · 언제 이 결정을 바꿀 것인가)

1. **실시간(초 단위) 프로필 갱신 요구 발생 시**: 하위 저장소 병합 후 24시간 이내 반영으로 부족해지면 GitHub App 단기 토큰 기반 `repository_dispatch` 발송 워크플로를 `settlebook`·`pdf-flow-server`에 추가하는 `ADR-0004`를 검토합니다.
2. **하위 저장소 일일 전체 리포트 필요 시**: `settlebook`·`pdf-flow-server`에서 PR 외 일일 회귀 실측이 필요해지면 `weekly-report.yml` 주기를 상향하고 `rulesets/catalog.json`의 `automated_sync_workflows`를 동시에 갱신합니다.
