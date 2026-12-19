---
title: references
description: coralstay/.github 거버넌스 정책과 규칙 집합 명세의 근거가 되는 GitHub 공식 문서 출처 목록
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

# 공식 참고 문헌 (`references/`)

<!-- [왜] 거버넌스 결정이 추측이 아니라 GitHub 공식 문서와 REST API 규격에 근거했음을 추적 가능하게 유지한다. -->
<!-- [동작] 저장소 규칙 집합, Copilot 코드 리뷰, 경로별 지침, 기본 커뮤니티 건강 파일, 계정 요금제 제약의 공식 출처를 정리한다. -->
<!-- [확인] docsync check --strict . 및 source-header lint --strict .로 형식 정합성을 검증한다. -->
<!-- [한계] GitHub 정책과 REST API 스키마는 수시로 변경되므로 주요 변경 전 공식 문서를 재확인한다. -->

| 주제 | 공식 문서 경로 | 반영 항목 |
| :--- | :--- | :--- |
| **저장소 규칙 집합 (Repository Rulesets)** | GitHub Docs — `About rulesets` / `REST API endpoints for rules` | `T1`, `T4`, `rulesets/catalog.json`, `scripts/sync_github_governance.py` |
| **GitHub Copilot 코드 리뷰 & 자동 댓글 해소** | GitHub Docs — `Using GitHub Copilot code review` / `Configuring automatic code review by Copilot` | 초안 병합 요청(Draft Pull Request) → 수정 커밋 푸시 → 자동 댓글 해소 흐름 |
| **경로별 Copilot 사용자 지침** | GitHub Docs — `Adding repository custom instructions for GitHub Copilot` | `T3`, `.github/instructions/*.instructions.md` (`applyTo`, `excludeAgent`) |
| **계정 전역 기본 커뮤니티 건강 파일** | GitHub Docs — `Creating a default community health file` | `coralstay/.github` 저장소 명명, `SECURITY.md`, `CONTRIBUTING.md`, `pull_request_template.md` |
| **개인 계정 대 조직 계정 기능 경계** | GitHub Docs — `Managing a merge queue` / `Automatically merging a pull request` | 병합 대기열(Merge Queue) 조직 전용 한계, 비공개 저장소 무료 요금제 경계 |
| **GitHub Actions 공급망 보안** | GitHub Docs — `Security hardening for GitHub Actions` | 40자리 불변 커밋 해시 고정, 최소 권한 `permissions`, `integration_id: 15368` |
