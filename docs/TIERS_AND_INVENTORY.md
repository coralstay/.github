---
title: tiers-and-inventory
description: coralstay 원격 49개 저장소의 보호 수준(엄격 보호 Strict · 표준 보호 Standard · 기본 위생 Baseline) 분류, 필수 상태 검사 목록 및 제외 대상 정본 표
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-24'
---

# 저장소 보호 수준 분류 및 거버넌스 목록 (`49`개)

<!-- [왜] 서비스·도구·문서 저장소마다 위험도와 변경 빈도가 다르므로 획일적 차단 대신 보호 강도별 기준을 명시해야 한다. -->
<!-- [동작] 원격 49개 저장소를 엄격 보호(Strict), 표준 보호(Standard), 기본 위생(Baseline), 비공개, 제외로 분류해 rulesets/catalog.json과 1:1 매핑한다. -->
<!-- [확인] python3 scripts/sync_github_governance.py --audit로 원격 실제 상태와 본 분류표의 일치 여부를 확인한다. -->
<!-- [한계] 신규 저장소를 생성하거나 서비스 성숙도가 바뀌면 본 문서, rulesets/catalog.json, dev-toolchain repos.tsv를 함께 갱신해야 한다. -->

## 1. 보호 수준별 요약 (기준일: `2026-12-24`)

| 보호 수준 | 개수 | 규칙 집합(Rulesets) | 필수 상태 검사 | Copilot 자동 리뷰 | 대화 해소 필수 | 병합 방식 |
| :--- | ---: | :---: | :---: | :---: | :---: | :--- |
| **엄격 보호 (`Strict`)** | `2` | 활성 (`main`) | 활성 (`strict`, `id=15368`) | 활성 (`draft` 1회 · `push` 비활성) | **활성** | 스쿼시 전용 |
| **표준 보호 (`Standard`)** | `8` | 활성 (`main`) | 무필터 워크플로 보유 시 활성 | 활성 (`draft` 1회 · `push` 비활성) | 미적용 | 스쿼시 전용 |
| **기본 위생 · 최소 보호 (`Baseline Protected`)** | `1` | 최소 활성 (`main`) | 활성 (`strict`, `id=15368`) | 규칙 집합 미적용 | 미적용 | 스쿼시 전용 |
| **기본 위생 (`Baseline`)** | `30` | 없음 (직접 푸시 허용) | 없음 | 규칙 집합 미적용 | 미적용 | 스쿼시 허용 + 위생 활성 |
| **비공개 기본 위생 (`Private Baseline`)** | `2` | 불가 (개인 Free 제약) | 없음 | 없음 | 없음 | `delete_branch` + `update_branch` |
| **제외 (`claude` · 미등록·외부 포크)** | `6` | 미변경 | 미변경 | 미변경 | 미변경 | 소유권 규칙상 격리 |
| **합계** | **`49`** | `11`곳 규칙 집합 | `9`곳 필수 검사 | `10`곳 규칙 집합 리뷰 | `2`곳 차단 | — |

## 2. 엄격 보호 (`Strict`, `2`곳)

| 저장소 | 로컬 경로 | 필수 상태 검사 수 | 비고 |
| :--- | :--- | ---: | :--- |
| `settlebook` | `toy-project/settlebook` | `8` | 정산 백엔드·프론트엔드·인프라·SonarQube·비용 게이트; `weekly-copilot-review.yml` 수동 전용화 |
| `pdf-flow-server` | `toy-project/pdf-flow-server` | `9` | 문서 처리 백엔드·프론트엔드·인프라·SonarQube·비용 게이트; `weekly-copilot-review.yml` 수동 전용화 |

## 3. 표준 보호 (`Standard`, `8`곳)

| 저장소 | 로컬 경로 | 필수 상태 검사 수 | 비고 |
| :--- | :--- | ---: | :--- |
| `pg-orm-boundary-lab` | `pg-orm-boundary-lab` | `4` | `enforce_admins` 불일치 해소(`bypass_actors: []`), 경로별 Copilot 지침 적용 |
| `canary-rollout-lab` | `canary-rollout-lab` | `1` | `Canary Engine Scenarios & Static Gates` |
| `pdf-flow-markdown` | `toy-project/pdf-flow-markdown` | `1` | `Verify Spec, Guards & Security` |
| `enclave-ssh-queue` | `enclave-ssh-queue` | `1` | `build-and-test` (`macos-15`) |
| `docsync` | `docsync` | `2` | `Unit, Security & CLI Contract Tests (Python 3.9 / 3.12)` |
| `ebpf-wire-to-code-tracer` | `dev-tools/ebpf-wire-to-code-tracer` | `0` | `release.yml` 전용(병합 요청 워크플로 없음 — 필수 검사 미설정) |
| `dev-toolchain` | `dev-tools/dev-toolchain` | `0` | `e2e-verify.yml`이 `paths:` 필터를 사용하므로 필수 검사 제외(무한 대기 방지), 스쿼시 전용 통일 |
| `.github` | `dev-tools/github-governance` | `1` | `Verify Governance Spec, Headers & Docs` (본 저장소) |

## 4. 기본 위생 (`Baseline`, `31`곳)

- **기본 위생 · 최소 보호 (`Baseline Protected`, `1`곳)**: `coralstay` (`.github-profile`) — `Verify Hub Integrity & Unit Tests` 1건만 필수 검사, 규칙 집합 `copilot_code_review` 미적용. `weekly-hub.yml`(매일 10:00 KST) 및 `sync-profile-metrics.yml`(매일 11:00 KST) 일일 자동 동기화·자동 병합 운영([`ADR-0003`](adr/0003-daily-profile-hub-metrics-auto-sync.md)).
- **기본 위생 (`Baseline`, `30`곳)**: `agent-orchestrator`, `bin`, `central-docs-collector`, `claude-code-agile-hooks`, `cli-showcase`, `cloud-devops`, `coding-agent-git-commit-tool`, `coding-style-refactoring-principles`, `coralstay-software-factory`, `crawl-forge`, `databases`, `doctree`, `engineering-baselines`, `engineering-standards`, `freeride`, `handcrafted-cpp`, `handcrafted-java`, `handcrafted-python`, `homebrew-tap`, `networking`, `omnivim`, `papers-i-must-read`, `refactoring-domain`, `refactoring-mechanical`, `requirements-engineering`, `session-checkpoints`, `software-architecture`, `source-header`, `troubleshooting`, `workspace-audit` — `allow_auto_merge`, `delete_branch_on_merge`, `allow_update_branch`, `allow_squash_merge`, `secret_scanning`, `secret_scanning_push_protection` 활성화.

## 5. 비공개 및 제외 대상 (`8`곳)

- **비공개 기본 위생 (`Private Baseline`, `2`곳, `antigravity`)**: `infra-cost-radar`, `upkeep` — 개인 무료 요금제 범위 내 `delete_branch_on_merge=true`, `allow_update_branch=true`만 적용.
- **`claude` 담당 격리 (`1`곳)**: `react-next-spring-postgresql-terraform-aws` — 변경 전면 금지.
- **`repos.tsv` 미등록 원격 및 외부 포크 (`5`곳)**: `Backlog.md`, `central-docs`, `github-gardenning`, `langgraph`, `llama_index` — 소유권 미확정(`unknown`) 또는 외부 참조 포크로 변경 금지.

## 6. 계정 자동 동기화 워크플로 원장 (`ADR-0003`)

| 저장소 | 워크플로 | 주기 (`UTC` / `KST`) | 자동 병합 | 실행 스크립트 | 근거 |
| :--- | :--- | :--- | :---: | :--- | :---: |
| `coralstay` | `.github/workflows/weekly-hub.yml` | `0 1 * * *` (매일 10:00 KST + `repository_dispatch`) | **활성 (스쿼시)** | `docsync hub --git-show`, `build_verification_hub.py`, `fetch_github_metrics.py`, `render_hero_svg.py` | [`ADR-0003`](adr/0003-daily-profile-hub-metrics-auto-sync.md) |
| `coralstay` | `.github/workflows/sync-profile-metrics.yml` | `0 2 * * *` (매일 11:00 KST) | **활성 (스쿼시)** | `fetch_github_metrics.py`, `render_hero_svg.py` | [`ADR-0003`](adr/0003-daily-profile-hub-metrics-auto-sync.md) |
| `.github` | `.github/workflows/daily-automation-audit.yml` | `30 1 * * *` (매일 10:30 KST) | 미적용 (읽기 감사) | `scripts/sync_github_governance.py --audit-workflows` | [`ADR-0003`](adr/0003-daily-profile-hub-metrics-auto-sync.md) |
| `settlebook` | `.github/workflows/weekly-report.yml` | `0 0 * * 1` (매주 월요일 09:00 KST) | 수동/검토 | `generate_verification_reports.py`, `docsync sync` | [`ADR-0003`](adr/0003-daily-profile-hub-metrics-auto-sync.md) |
| `pdf-flow-server` | `.github/workflows/weekly-report.yml` | `0 0 * * 1` (매주 월요일 09:00 KST) | 수동/검토 | `generate_verification_reports.py`, `docsync sync` | [`ADR-0003`](adr/0003-daily-profile-hub-metrics-auto-sync.md) |
