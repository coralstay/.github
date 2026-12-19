---
title: CONTRIBUTING
description: coralstay 계정 전체 저장소에 상속되는 기본 병합 요청, 커밋 서명 및 코드 리뷰 기여 가이드
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

# 기여 가이드 (Contributing Guide)

<!-- [왜] 1인 및 코딩 에이전트 협업 환경에서 모든 저장소가 동일한 GitHub 표준 병합 요청 절차를 따르도록 기본 지침을 단일 정본으로 제공한다. -->
<!-- [동작] coralstay/.github 기본 커뮤니티 건강 파일로 상속되며 초안 병합 요청, 서명 커밋, 스쿼시 병합, 결정적 지속적 통합 통과 기준을 안내한다. -->
<!-- [확인] source-header lint --strict 및 docsync check --strict로 형식과 링크 정합성을 검증한다. -->
<!-- [한계] 개별 저장소에 자체 CONTRIBUTING.md가 있으면 저장소별 파일이 우선하며, 계층별 상세 규칙은 rulesets/catalog.json이 정본이다. -->

## 1. 표준 작업 흐름 (GitHub Standard Workflow)

1. `main`에서 단기 작업 분기(`feat/*`, `fix/*`, `docs/*`, `chore/*`)를 생성합니다.
2. 모든 커밋은 `SSH` 서명을 포함하며, 소스·문서 파일은 `source-header` 머리말과 4절 주석(`[왜]`, `[동작]`, `[확인]`, `[한계]`) 규격을 따릅니다.
3. 보호 저장소(`엄격 보호 (Strict)` · `표준 보호 (Standard)`)에서는 병합 요청(Pull Request)을 먼저 **초안 병합 요청(Draft Pull Request)** 으로 열어 GitHub Copilot 코드 리뷰 1차 검토와 지속적 통합(Continuous Integration) 검사를 확인합니다.
4. 유효한 지적 사항은 텍스트 답글만 남기지 않고 **수정 커밋 푸시**로 반영합니다. `ADR-0002`에 따라 `review_on_push`는 비활성(`false`)이며, 수정 커밋 검증 및 Copilot 할당량 소진·장애 폴백 시에는 **작성 에이전트 자가 해소를 금지**합니다.
   - **고위험 경로**(보안·인증·행 수준 보안·원장·데이터베이스 마이그레이션·인프라·배포·워크플로·규칙 정본): 사람이 직접 diff를 검토한 뒤 스레드를 해소(`Fail-Closed`)합니다.
   - **저위험 경로**(문서·일반 테스트·주석): 결정적 지속적 통합 통과 후 작성자와 분리된 읽기 전용 독립 리뷰어 에이전트가 수정 반영을 대조하고 스레드를 해소합니다.
5. 검토와 필수 상태 검사가 완료되면 준비 완료(`Ready for Review`)로 전환하고 `Squash and merge`(스쿼시 병합) 또는 자동 병합(Auto-Merge)으로 `main`에 반영합니다.

## 2. 거버넌스 정책 변경 절차

- 저장소 계층 이동, 규칙 집합(Repository Rulesets) 변경, 트레이드오프 재평가가 필요할 때는 [`docs/adr/`](docs/adr/README.md)에 새 아키텍처 결정 기록(Architecture Decision Record)을 추가하고 [`rulesets/catalog.json`](rulesets/catalog.json)을 함께 갱신합니다.
