---
title: adr-index
description: coralstay GitHub 표준 거버넌스 아키텍처 결정 기록(ADR) 목록 및 변경 이력 원장
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-23'
---

# 아키텍처 결정 기록 목록 (`docs/adr/`)

<!-- [왜] GitHub 거버넌스 정책은 팀 규모·요금제·도구 발전에 따라 바뀔 수 있으므로, 결정 배경과 대안·변경 이력을 불변 원장으로 축적한다. -->
<!-- [동작] 모든 거버넌스 의사결정을 번호순 ADR 파일로 관리하고, 기존 결정을 바꿀 때는 삭제하지 않고 새 ADR로 대체(Superseded)한다. -->
<!-- [확인] docsync check --strict . 및 source-header lint --strict .로 문서 무결성을 확인한다. -->
<!-- [한계] 결정이 실제 원격 저장소에 반영되었는지는 ADR 문서가 아니라 scripts/sync_github_governance.py --audit 실행 결과로 최종 판정한다. -->

## 결정 원장

| 번호 | 제목 | 상태 | 결정일 | 대체 관계 |
| :--- | :--- | :---: | :---: | :--- |
| [`ADR-0001`](0001-github-standard-governance-and-tradeoffs.md) | GitHub 공식 표준 거버넌스 전환 및 5대 트레이드오프(`T1`~`T5`) 확정 | `Partially Amended` | `2026-12-19` | `T1` `review_on_push` 항목 [`ADR-0002`](0002-copilot-quota-fallback-and-review-separation.md)로 개정 |
| [`ADR-0002`](0002-copilot-quota-fallback-and-review-separation.md) | Copilot 할당량 소진·장애 폴백 정책 및 `review_on_push: false` 전환 | `Accepted` | `2026-12-19` | [`ADR-0001`](0001-github-standard-governance-and-tradeoffs.md) 부분 개정 |
| [`ADR-0003`](0003-daily-profile-hub-metrics-auto-sync.md) | 프로필 통합 검증 허브 일일 자동 동기화 및 계정 자동화 원장 등록 | `Accepted` | `2026-12-23` | 보완 (`automated_sync_workflows` 신설) |

## 정책 변경 절차

1. [`TEMPLATE.md`](TEMPLATE.md)를 복사해 다음 번호 파일(`0002-<slug>.md`)을 생성합니다.
2. 기존 결정이 왜 더 이상 맞지 않는지(`Why`), 새 규칙이 어떻게 동작하는지(`How`), 어떤 실측으로 확인할지(`Verify`), 새 대가와 한계(`Limit`)를 기록합니다.
3. 대체되는 이전 ADR의 상태를 `Superseded by ADR-XXXX`로 갱신하고, [`../../rulesets/catalog.json`](../../rulesets/catalog.json)을 함께 수정한 뒤 병합 요청으로 반영합니다.
