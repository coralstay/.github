---
title: docs-index
description: coralstay/.github 거버넌스 문서, 아키텍처 결정 기록(ADR), 계층 분류표 및 보안 경계 전체 색인
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-23'
---

# 전체 문서 색인 (`coralstay/.github`)

<!-- [왜] 거버넌스 정책, 결정 변경 이력, 저장소 분류, 보안 경계 문서를 한 화면에서 탐색할 수 있게 정리한다. -->
<!-- [동작] docs/ 하위 문서와 루트 기본 커뮤니티 건강 파일, rulesets/ 정본의 역할과 링크를 표로 연결한다. -->
<!-- [확인] docsync check --strict . 및 source-header lint --strict . 통과로 링크와 메타데이터를 검증한다. -->
<!-- [한계] 원격 저장소 실시간 상태는 문서가 아니라 scripts/sync_github_governance.py --audit 출력이 정본이다. -->

| 문서 | 역할 | 갱신 조건 |
| :--- | :--- | :--- |
| [`adr/README.md`](adr/README.md) | 아키텍처 결정 기록(Architecture Decision Record) 목록 및 상태 원장 | 정책 신설·변경·폐기 시 |
| [`adr/0001-github-standard-governance-and-tradeoffs.md`](adr/0001-github-standard-governance-and-tradeoffs.md) | GitHub 공식 표준 전환 및 5대 트레이드오프(`T1`~`T5`) 확정 기록 | 기준선 문서(`ADR-0002` 부분 개정) |
| [`adr/0002-copilot-quota-fallback-and-review-separation.md`](adr/0002-copilot-quota-fallback-and-review-separation.md) | Copilot 할당량 소진·장애 4단계 폴백 정책 및 `review_on_push: false` 전환 | 할당량·요금제·팀 변화 시 재평가 |
| [`adr/0003-daily-profile-hub-metrics-auto-sync.md`](adr/0003-daily-profile-hub-metrics-auto-sync.md) | 프로필 통합 검증 허브 일일 자동 동기화·자동 병합 및 `.github` 일일 워크플로 감사 등록 | 동기화 주기·대상 워크플로 변경 시 |
| [`adr/TEMPLATE.md`](adr/TEMPLATE.md) | 후속 거버넌스 결정 기록 작성을 위한 표준 템플릿 | 템플릿 규격 변경 시 |
| [`TIERS_AND_INVENTORY.md`](TIERS_AND_INVENTORY.md) | 원격 `46`개 저장소의 보호 수준(`Strict`·`Standard`·`Baseline`)·비공개·제외 분류표 및 근거 | 저장소 추가·보호 수준 이동·소유권 변경 시 |
| [`security-boundary.md`](security-boundary.md) | 개인 계정 제약, 저장소 소유권 격리, 자동화 스크립트 안전 경계 | 권한 모델 또는 요금제 변경 시 |
| [`../rulesets/catalog.json`](../rulesets/catalog.json) | 기계 판독용 `Strict`·`Standard`·`Baseline` 규칙 집합 및 위생 설정 단일 정본 | `TIERS_AND_INVENTORY.md`와 동시 갱신 |
| [`../references/README.md`](../references/README.md) | GitHub 공식 문서 및 실무 참고 출처 목록 | 공식 API·정책 변경 확인 시 |
