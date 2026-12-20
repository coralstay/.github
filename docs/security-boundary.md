---
title: security-boundary
description: coralstay/.github 거버넌스 자동화, 저장소 소유권 격리 및 GitHub 개인 계정 보안 경계 명세
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-20'
---

# 보안 및 권한 경계 (`coralstay/.github`)

<!-- [왜] 46개 저장소의 원격 보호 규칙을 일괄 관리할 때 타 에이전트 담당 저장소 침범이나 무분별한 규칙 삭제를 코드 수준에서 차단해야 한다. -->
<!-- [동작] 담당 에이전트 격리 규칙, 개인 계정 플랫폼 제약, 드라이런 기본값, 구 브랜치 보호 제거 전 선행 검증 순서를 정의한다. -->
<!-- [확인] tests/test_sync_github_governance.py에서 제외 저장소 차단과 드라이런 불변성을 검증한다. -->
<!-- [한계] 개인 계정 전역 Copilot 설정(Settings > Copilot > Code review)은 GitHub REST API 제어 범위 밖이므로 계정 웹 설정에서 별도 확인해야 한다. -->

## 1. 저장소 소유권 격리 원칙

- 저장소 담당의 단일 정본은 `dev-tools/dev-toolchain/workspace/repos.tsv`입니다.
- `claude` 담당 저장소(`react-next-spring-postgresql-terraform-aws`)와 `repos.tsv` 미등록(`unknown`) 원격 저장소 3곳(`Backlog.md`, `central-docs`, `github-gardenning`)은 [`rulesets/catalog.json`](../rulesets/catalog.json)의 `excluded_repos`로 선언하며, [`scripts/sync_github_governance.py`](../scripts/sync_github_governance.py)가 어떤 플래그로도 수정 API를 호출하지 못하게 차단합니다.

## 2. 규칙 집합 전환 안전 순서

- 구 브랜치 보호 규칙(Classic Branch Protection)을 저장소 규칙 집합(Repository Rulesets)으로 이전할 때는 **먼저 저장소 규칙 집합을 `active` 상태로 생성·검증한 뒤**에만 구 브랜치 보호 규칙을 삭제합니다. 보호 공백 구간을 만들지 않습니다.
- [`scripts/sync_github_governance.py`](../scripts/sync_github_governance.py)는 `--execute`를 명시하지 않으면 기본적으로 드라이런(읽기 전용 계획 출력)으로만 동작합니다.
- 모든 `required_status_checks` 규칙에는 GitHub Actions 공식 앱 식별자(`integration_id: 15368`)를 고정해 타 앱·토큰의 상태 검사 위조를 방지합니다.

## 3. GitHub 개인 계정(GitHub Free) 플랫폼 경계

| 기능 | 공개 저장소 | 비공개 저장소 | 비고 |
| :--- | :---: | :---: | :--- |
| 저장소 규칙 집합(Repository Rulesets) | 지원 | 미지원 | 비공개 2곳(`infra-cost-radar`, `upkeep`)은 규칙 집합 제외 |
| 자동 병합(Auto-Merge) | 지원 | 미지원 | 비공개 2곳은 `allow_auto_merge=false` 유지 |
| 비밀 스캔 · 푸시 보호 | 지원 | 미지원 | 공개 `antigravity` 저장소 전수 활성화 |
| 규칙 집합 내 `copilot_code_review` | 지원 (`2026-12-19` 실측) | 미지원 | Copilot Pro 등 유료 작성자 한도(프리미엄 요청) 사용 |
| 병합 대기열(Merge Queue) | 미지원 | 미지원 | GitHub 조직(Organization) 소유 저장소 전용 |

## 4. `source-header` 제외 경계

- GitHub 플랫폼이 자체 문법으로 파싱하는 [`pull_request_template.md`](../pull_request_template.md), `.github/pull_request_template.md`, `.github/instructions/*.instructions.md`(GitHub 전용 프론트매터 `applyTo`·`excludeAgent` 사용), 선언용 JSON(`rulesets/**`)은 `.source-header.json` 제외 목록에 명시적으로 등록해 도구 간 스키마 충돌을 방지합니다.
