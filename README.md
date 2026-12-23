---
title: coralstay/.github
description: coralstay GitHub 계정 표준 거버넌스 정본, 계정 전역 기본 커뮤니티 건강 파일, 아키텍처 결정 기록(ADR) 및 저장소 규칙 집합(Rulesets) 명세
authors: [coralstay, ai-antigravity]
license: Apache-2.0
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-23'
---

# coralstay/.github (GitHub Governance)

<!-- [왜] 계정 전체 저장소에 분산된 GitHub 브랜치 보호·자동 병합·Copilot 코드 리뷰·보안 설정과 트레이드오프 결정을 단일 정본으로 관리하고 변경 이력을 추적한다. -->
<!-- [동작] GitHub 특수 저장소(.github)로서 기본 커뮤니티 건강 파일을 상속하고, rulesets/catalog.json과 scripts/sync_github_governance.py로 원격 설정을 감사·동기화한다. -->
<!-- [확인] python3 -m unittest discover -s tests -v, source-header lint --strict ., docsync check --strict ., sync_github_governance.py --audit로 검증한다. -->
<!-- [한계] 개인 계정(GitHub Free) 제약으로 조직 전용 병합 대기열(Merge Queue)과 비공개 저장소 규칙 집합은 적용 범위에서 제외하며, claude 담당 저장소는 읽기 전용으로 격리한다. -->

- **소개**: `coralstay` 계정 전체 저장소에 적용하는 GitHub 공식 표준 거버넌스(저장소 규칙 집합, Copilot 코드 리뷰, 자동 병합, 기본 보안 토글)의 의사결정 기록과 선언적 정본을 관리하는 특수 저장소(`coralstay/.github`)입니다.
- **실측 · 특징**: 원격 `49`개 저장소를 3단계 보호 수준(`엄격 보호 (Strict)` `2`곳, `표준 보호 (Standard)` `8`곳, `기본 위생 (Baseline)` `31`곳)과 비공개(`2`)·제외(`6`)로 분류하고, Python 3.9 이상 표준 라이브러리 전용 감사·동기화 스크립트로 원격 드리프트를 판정합니다.
- **색인 · 설치**: [`SECURITY.md`](SECURITY.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`pull_request_template.md`](pull_request_template.md) · [`rulesets/catalog.json`](rulesets/catalog.json) · [`scripts/sync_github_governance.py`](scripts/sync_github_governance.py)
- **운영 · 보안 경계**: [보안 및 권한 경계 (`docs/security-boundary.md`)](docs/security-boundary.md) · [아키텍처 결정 기록 (`docs/adr/README.md`)](docs/adr/README.md) · [저장소 보호 수준 분류표 (`docs/TIERS_AND_INVENTORY.md`)](docs/TIERS_AND_INVENTORY.md) · [전체 문서 (`docs/README.md`)](docs/README.md)
- **검증 · 근거**: [ADR-0001 표준 전환](docs/adr/0001-github-standard-governance-and-tradeoffs.md) · [ADR-0002 할당량 폴백·분리](docs/adr/0002-copilot-quota-fallback-and-review-separation.md) · [ADR-0003 일일 자동 동기화 원장](docs/adr/0003-daily-profile-hub-metrics-auto-sync.md) · [지속적 통합 워크플로 (`ci.yml`)](.github/workflows/ci.yml) · [일일 자동화 감사 (`daily-automation-audit.yml`)](.github/workflows/daily-automation-audit.yml) · [공식 출처 (`references/README.md`)](references/README.md)

---

## 1. 핵심 구조

```mermaid
flowchart LR
    ADR["docs/adr/\n의사결정 및 재평가 이력"] --> Cat["rulesets/catalog.json\nStrict · Standard · Baseline 정본"]
    Cat --> Script["scripts/sync_github_governance.py\n--audit · --apply-hygiene · --apply-rulesets"]
    Script --> Remote["GitHub REST API\nRulesets · Repo Settings · Security"]
    Health["SECURITY.md · CONTRIBUTING.md\npull_request_template.md"] --> Inherit["coralstay 전 저장소 기본 상속"]
    Inst["templates/instructions/\n경로별 Copilot 지침 템플릿"] --> Repos["Strict · Standard 코드 저장소"]
```

| 보호 수준 | 대상 저장소 수 | 핵심 보호 규칙 | Copilot 코드 리뷰 | 대화 해소 필수 |
| :--- | ---: | :--- | :---: | :---: |
| **엄격 보호 (`Strict`)** | `2` (`settlebook`, `pdf-flow-server`) | 저장소 규칙 집합 + 필수 검사 + 서명 + 스쿼시 전용 | 규칙 집합 활성 (초안 1회) | **활성** |
| **표준 보호 (`Standard`)** | `8` (`pg-orm-boundary-lab` 등) | 저장소 규칙 집합 + 서명 + 스쿼시 전용 (+ 무필터 필수 검사) | 규칙 집합 활성 (초안 1회) | 미적용 |
| **기본 위생 (`Baseline`)** | `31` (`coralstay` 1곳 최소 보호 + `30`곳 위생) | `coralstay`만 최소 규칙 집합, 나머지 직접 푸시 허용 | 규칙 집합 미적용 | 미적용 |
| **비공개 · 제외** | `8` (비공개 `2` · `claude` `1` · 미등록·외부 포크 `5`) | 비공개는 기본 분기 위생만 적용, `claude`·미등록·포크는 미변경 | 제외 | 제외 |

---

## 2. 저장소 구조

```text
dev-tools/github-governance/ (원격: coralstay/.github)
├── SECURITY.md · CONTRIBUTING.md · pull_request_template.md   # 계정 전역 기본 파일
├── rulesets/catalog.json                                      # Strict · Standard · Baseline 정본
├── templates/instructions/                                    # 경로별 Copilot 지침 템플릿
├── scripts/sync_github_governance.py                          # 원격 드리프트 감사·적용 도구
├── tests/test_sync_github_governance.py                       # 단위·제외 가드·페이로드 테스트
├── docs/
│   ├── README.md · security-boundary.md · TIERS_AND_INVENTORY.md
│   └── adr/ (README.md · TEMPLATE.md · 0001-github-standard-governance-and-tradeoffs.md)
├── references/README.md                                       # GitHub 공식 문서 출처
└── .github/workflows/ci.yml                                   # 단위 테스트·source-header·docsync 검증
```

---

## 3. 빠른 시작

```bash
python3 -m unittest discover -s tests -v                  # 규칙 생성·제외 가드·자동화 원장 단위 테스트
python3 scripts/sync_github_governance.py --audit         # 원격 저장소 드리프트 읽기 전용 감사
python3 scripts/sync_github_governance.py --audit-workflows # 등록된 공개 자동 동기화 워크플로 활성·크론 감사
python3 scripts/sync_github_governance.py --apply-hygiene # 기본 드라이런 (실제 적용은 --execute 추가)
~/githubs/bin/source-header lint --strict .               # 머리말 및 4절 주석 검사
~/githubs/bin/docsync check --strict .                    # 문서 매트릭스 및 README 포맷 검사
```

---

## 4. 문서 지도

- [전체 문서 색인 (`docs/README.md`)](docs/README.md)
- [아키텍처 결정 기록 색인 (`docs/adr/README.md`)](docs/adr/README.md) · [ADR-0001 표준 전환](docs/adr/0001-github-standard-governance-and-tradeoffs.md) · [ADR-0002 할당량 폴백·작성-검토 분리](docs/adr/0002-copilot-quota-fallback-and-review-separation.md) · [ADR-0003 일일 자동 동기화 원장](docs/adr/0003-daily-profile-hub-metrics-auto-sync.md) · [신규 ADR 템플릿](docs/adr/TEMPLATE.md)
- [저장소 보호 수준 분류 및 현황 (`docs/TIERS_AND_INVENTORY.md`)](docs/TIERS_AND_INVENTORY.md)
- [보안 및 권한 경계 (`docs/security-boundary.md`)](docs/security-boundary.md)
- [공식 참고 문헌 (`references/README.md`)](references/README.md)

---

## 5. 적용 경계 및 라이선스

- 본 저장소의 결정 사항은 영구 고정이 아니며, 팀 구성·요금제·워크플로 변경 시 [`docs/adr/TEMPLATE.md`](docs/adr/TEMPLATE.md)로 후속 아키텍처 결정 기록(`ADR-0002` 이후)을 작성해 기존 결정을 대체(`Superseded`)하는 방식으로 진화합니다.
- 개인 계정(GitHub Free) 한계로 조직 전용 병합 대기열(Merge Queue)은 제외하며, `claude` 담당 저장소(`react-next-spring-postgresql-terraform-aws`)와 `repos.tsv` 미등록·외부 포크 저장소 `5`곳은 스크립트에서 하드코딩 가드로 변경을 차단합니다.
- 라이선스: [Apache License 2.0 (`LICENSE`)](LICENSE)
