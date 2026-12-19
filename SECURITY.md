---
title: SECURITY
description: coralstay 계정 전체 공개 저장소에 상속되는 기본 보안 취약점 제보 및 처리 정책
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

# 보안 정책 (Security Policy)

<!-- [왜] coralstay 계정의 모든 공개 저장소에 공통 보안 제보 경로와 비밀 노출 대응 원칙을 일관되게 제공한다. -->
<!-- [동작] GitHub 기본 커뮤니티 건강 파일(coralstay/.github/SECURITY.md)로 배치되어 개별 SECURITY.md가 없는 모든 저장소에 자동 상속된다. -->
<!-- [확인] GitHub 저장소 Security 탭과 docsync check --strict 및 source-header lint --strict로 검증한다. -->
<!-- [한계] 개별 저장소별 상세 위협 모델과 권한 경계는 각 저장소의 docs/security/ 또는 SECURITY.md가 우선 적용된다. -->

## 1. 취약점 제보 방법

- 공개 이슈(Public Issue)나 병합 요청(Pull Request) 본문에 비밀 키, 인증 토큰, 재현용 공격 페이로드를 올리지 마십시오.
- 보안 취약점은 각 저장소의 `Security > Advisories > Report a vulnerability`(비공개 취약점 제보) 기능을 우선 사용해 제보합니다.
- 비공개 제보 기능이 열려 있지 않은 저장소에서는 저장소 소유자(`@coralstay`)에게 최소 재현 조건과 영향 범위만 먼저 전달합니다.

## 2. 비밀 노출 및 공급망 기본 가드

- 공개 저장소는 GitHub 비밀 스캔(Secret Scanning) 및 푸시 보호(Push Protection)를 기본 활성화합니다.
- 모든 `main` 브랜치 커밋은 `SSH` 서명 검증(`Verified`)을 원칙으로 하며, 외부 GitHub Actions는 40자리 불변 커밋 해시(`SHA`) 고정을 기본 기준으로 삼습니다.
- 상세 거버넌스 정책과 예외 경계는 [보안 및 권한 경계 문서](docs/security-boundary.md) 및 [아키텍처 결정 기록 ADR-0001](docs/adr/0001-github-standard-governance-and-tradeoffs.md)을 참조합니다.
