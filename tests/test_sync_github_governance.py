#!/usr/bin/env python3
# ---
# title: test-sync-github-governance
# description: rulesets/catalog.json 정합성, 3단계 보호 수준(Strict·Standard·Baseline) 규칙 집합 페이로드 생성, claude 담당 저장소 격리 및 드리프트 판정 단위 테스트
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-19'
# updated_date: '2026-12-20'
# ---
# [왜] 거버넌스 스크립트가 오작동하면 계정 전체 저장소에 잘못된 보호 규칙을 적용하거나 타 에이전트 담당 저장소를 침범할 수 있다.
# [동작] 네트워크 없이 catalog.json 로드, Strict·Standard·Baseline 규칙 집합 생성, 제외 저장소 예외 발생, 드리프트 탐지 로직을 unittest로 검증한다.
# [확인] python3 -m unittest discover -s tests -v 실행으로 전체 통과 여부를 확인한다.
# [한계] 실제 GitHub REST API 호출 응답 포맷 변화는 scripts/sync_github_governance.py --audit 원격 실측으로 별도 검증한다.

"""Offline unit tests for coralstay/.github governance catalog and sync logic."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import sync_github_governance as gov  # noqa: E402


class TestGitHubGovernance(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = gov.load_catalog()

    def test_catalog_counts_and_exclusions(self) -> None:
        names = {r["name"] for r in self.catalog["repos"]}
        excluded = self.catalog["excluded_repos"]
        self.assertEqual(len(names), 42)
        self.assertEqual(len(excluded), 6)
        for added in ("erp-toy", "refactoring-mechanical", "refactoring-domain"):
            entry = next(r for r in self.catalog["repos"] if r["name"] == added)
            self.assertEqual(entry["tier"], "baseline")
        for isolated in ("react-next-spring-postgresql-terraform-aws", "langgraph", "llama_index"):
            self.assertIn(isolated, excluded)
            self.assertNotIn(isolated, names)

    def test_excluded_repo_mutation_blocked(self) -> None:
        fake = {"name": "react-next-spring-postgresql-terraform-aws", "tier": "strict"}
        with self.assertRaises(ValueError):
            gov.build_ruleset_payload(self.catalog, fake)
        with self.assertRaises(ValueError):
            gov.build_hygiene_patch(self.catalog, fake)

    def test_strict_ruleset_enables_thread_resolution_and_copilot(self) -> None:
        entry = next(r for r in self.catalog["repos"] if r["name"] == "settlebook")
        payload = gov.build_ruleset_payload(self.catalog, entry)
        self.assertIsNotNone(payload)
        assert payload is not None
        self.assertEqual(payload["bypass_actors"], [])
        rules = {r["type"]: r for r in payload["rules"]}
        self.assertTrue(rules["pull_request"]["parameters"]["required_review_thread_resolution"])
        self.assertEqual(rules["pull_request"]["parameters"]["required_approving_review_count"], 0)
        self.assertEqual(rules["pull_request"]["parameters"]["allowed_merge_methods"], ["squash"])
        self.assertTrue(rules["copilot_code_review"]["parameters"]["review_draft_pull_requests"])
        self.assertFalse(rules["copilot_code_review"]["parameters"]["review_on_push"])
        self.assertEqual(len(rules["required_status_checks"]["parameters"]["required_status_checks"]), 8)

    def test_fallback_policy_enforces_author_separation_and_high_risk_human_gate(self) -> None:
        policy = self.catalog.get("fallback_policy") or {}
        self.assertEqual(policy.get("adr"), "ADR-0002")
        self.assertTrue(policy.get("forbid_author_self_resolve"))
        self.assertTrue(policy.get("deterministic_ci_always_fail_closed"))
        self.assertEqual(policy.get("high_risk_resolver"), "human")
        self.assertEqual(policy.get("low_risk_resolver"), "independent-read-only-reviewer")
        self.assertIn(".github/workflows/**", policy.get("high_risk_globs") or [])
        self.assertIn("infra/**", policy.get("high_risk_globs") or [])

    def test_standard_without_pr_workflow_omits_status_checks(self) -> None:
        entry = next(r for r in self.catalog["repos"] if r["name"] == "dev-toolchain")
        payload = gov.build_ruleset_payload(self.catalog, entry)
        self.assertIsNotNone(payload)
        assert payload is not None
        rules = {r["type"]: r for r in payload["rules"]}
        self.assertFalse(rules["pull_request"]["parameters"]["required_review_thread_resolution"])
        self.assertNotIn("required_status_checks", rules)
        self.assertIn("copilot_code_review", rules)

    def test_baseline_protected_profile_disables_copilot_review(self) -> None:
        entry = next(r for r in self.catalog["repos"] if r["name"] == "coralstay")
        payload = gov.build_ruleset_payload(self.catalog, entry)
        self.assertIsNotNone(payload)
        assert payload is not None
        rules = {r["type"]: r for r in payload["rules"]}
        self.assertNotIn("copilot_code_review", rules)
        self.assertIn("required_status_checks", rules)

    def test_baseline_has_no_ruleset_and_enables_security(self) -> None:
        entry = next(r for r in self.catalog["repos"] if r["name"] == "papers-i-must-read")
        self.assertIsNone(gov.build_ruleset_payload(self.catalog, entry))
        patch = gov.build_hygiene_patch(self.catalog, entry)
        self.assertTrue(patch["allow_update_branch"])
        self.assertTrue(patch["allow_auto_merge"])
        self.assertEqual(patch["security_and_analysis"]["secret_scanning"]["status"], "enabled")

    def test_drift_detection_catches_legacy_bp_and_missing_ruleset(self) -> None:
        entry = next(r for r in self.catalog["repos"] if r["name"] == "settlebook")
        live_repo = {
            "delete_branch_on_merge": True,
            "allow_update_branch": False,
            "allow_merge_commit": False,
            "allow_squash_merge": True,
            "allow_rebase_merge": False,
            "allow_auto_merge": True,
            "security_and_analysis": {
                "secret_scanning": {"status": "enabled"},
                "secret_scanning_push_protection": {"status": "enabled"},
                "dependabot_security_updates": {"status": "enabled"},
            },
        }
        findings = gov.compute_repo_drift(self.catalog, entry, live_repo, [], has_classic_bp=True)
        self.assertIn("allow_update_branch mismatch", findings)
        self.assertIn("legacy classic branch protection still active", findings)
        self.assertIn("missing ruleset 'coralstay-main-standard'", findings)


if __name__ == "__main__":
    unittest.main()
