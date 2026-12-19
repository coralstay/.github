---
title: adr-template
description: 후속 GitHub 거버넌스 의사결정 변경을 기록하기 위한 Architecture Decision Record 표준 템플릿
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

# ADR-XXXX: 결정 제목

<!-- [왜] 후속 거버넌스 변경 시 Why · How · Verify · Limit 4단 프레임워크와 재평가 조건을 빠짐없이 남기기 위한 템플릿이다. -->
<!-- [동작] 신규 결정 작성 시 복사해 번호·상태·본문을 채우고 docs/adr/README.md에 등록한다. -->
<!-- [확인] source-header lint --strict로 메타데이터 규격을 확인한다. -->
<!-- [한계] 템플릿 자체는 정책 효력이 없으며 번호가 부여된 Accepted ADR만 유효하다. -->

- **상태**: `Proposed` | `Accepted` | `Superseded by ADR-YYYY` | `Deprecated`
- **결정일**: `YYYY-MM-DD`
- **관련 보호 수준**: `엄격 보호 (Strict)` / `표준 보호 (Standard)` / `기본 위생 (Baseline)` / `전체`
- **대체 대상**: 없음 (또는 `ADR-XXXX`)

---

## 1. 왜 필요한가 (Why · 문제와 배경)

- 현재 겪고 있는 구체적 불편·장애·비용·실측 수치:
- 현행 유지 시 해결되지 않는 이유:

## 2. 어떻게 동작하는가 (How · 결정 내용과 대안 비교)

### 확정안
- 변경되는 GitHub 설정, 규칙 집합(Rulesets), 워크플로, 지침 파일:

### 검토 후 기각한 대안
- 대안 B:
- 기각 사유:

## 3. 무엇으로 확인하는가 (Verify · 판정 기준)

- 실행 명령 및 통과 기준:
- 원격 실측 확인 항목:

## 4. 어디까지이고 대가·한계는 무엇인가 (Limit & Trade-off)

- 의도적으로 제외하는 범위:
- 감수하는 단점·운영 비용·남는 한계:

## 5. 재평가 조건 (Re-evaluation Triggers · 언제 이 결정을 바꿀 것인가)

- 아래 조건 중 하나가 발생하면 후속 ADR을 작성해 본 결정을 재검토합니다.
  1. 조건 1:
  2. 조건 2:
