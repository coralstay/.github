#!/usr/bin/env python3
# ---
# title: sync-github-governance
# description: rulesets/catalog.json 단일 정본을 기준으로 coralstay 원격 저장소의 규칙 집합과 보안·병합 위생을 감사·동기화하는 표준 라이브러리 도구
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-19'
# updated_date: '2026-12-23'
# ---
# [왜] 계정 전체 저장소의 규칙 집합, 병합 옵션, 보안 토글과 자동 동기화 워크플로를 수동 웹 클릭으로 관리하면 저장소 간 드리프트와 타 에이전트 저장소 침범 위험이 생긴다.
# [동작] rulesets/catalog.json을 읽어 원격 GitHub REST API 상태와 비교(--audit), 공개 자동 동기화 워크플로 활성·크론·자동 병합 감사(--audit-workflows)를 수행하고, --execute 지정 시에만 위생 설정(--apply-hygiene)과 규칙 집합(--apply-rulesets)을 멱등 반영한다.
# [확인] tests/test_sync_github_governance.py 단위 테스트 및 실제 coralstay 계정 대상 --audit·--audit-workflows 실행으로 검증한다.
# [한계] 개인 계정 전역 Copilot 설정(Settings > Copilot > Code review)은 REST API 범위 밖이며, excluded_repos에 등록된 저장소는 어떤 옵션으로도 변경할 수 없다.

"""Declarative GitHub governance audit and sync engine for coralstay/.github."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any
import urllib.error
import urllib.request


DEFAULT_CATALOG_PATH = Path(__file__).resolve().parent.parent / "rulesets" / "catalog.json"


def load_catalog(path: Path = DEFAULT_CATALOG_PATH) -> dict[str, Any]:
    """Load and structurally validate rulesets/catalog.json."""
    data = json.loads(path.read_text(encoding="utf-8"))
    validate_catalog(data)
    return data


def validate_catalog(catalog: dict[str, Any]) -> None:
    """Validate tier references, duplicate repo entries, and exclusion isolation."""
    tiers = catalog.get("tiers") or {}
    repos = catalog.get("repos") or []
    excluded = set((catalog.get("excluded_repos") or {}).keys())
    seen: set[str] = set()

    for entry in repos:
        name = entry["name"]
        tier = entry["tier"]
        if tier not in tiers:
            raise ValueError(f"Unknown tier '{tier}' for repo '{name}'")
        if name in excluded:
            raise ValueError(f"Repo '{name}' appears in both managed repos and excluded_repos")
        if name in seen:
            raise ValueError(f"Duplicate repo entry '{name}' in catalog")
        seen.add(name)

    seen_workflows: set[tuple[str, str]] = set()
    for workflow_entry in catalog.get("automated_sync_workflows") or []:
        repo_name = workflow_entry.get("repo") or ""
        workflow_path = workflow_entry.get("workflow_path") or ""
        schedule_utc = workflow_entry.get("schedule_utc") or ""
        adr_reference = workflow_entry.get("adr") or ""
        registered_scripts = workflow_entry.get("scripts") or []
        if repo_name in excluded:
            raise ValueError(f"Automated sync workflow targets excluded repo '{repo_name}'")
        if repo_name not in seen:
            raise ValueError(f"Automated sync workflow references unmanaged repo '{repo_name}'")
        if not workflow_path.startswith(".github/workflows/"):
            raise ValueError(f"Invalid workflow_path '{workflow_path}' for repo '{repo_name}'")
        if not schedule_utc or not adr_reference or not registered_scripts:
            raise ValueError(f"Incomplete automated_sync_workflows entry for '{repo_name}:{workflow_path}'")
        workflow_key = (repo_name, workflow_path)
        if workflow_key in seen_workflows:
            raise ValueError(f"Duplicate automated_sync_workflows entry '{repo_name}:{workflow_path}'")
        seen_workflows.add(workflow_key)


def assert_not_excluded(catalog: dict[str, Any], repo_name: str) -> None:
    """Block any mutation attempt against excluded (claude-owned / unknown) repositories."""
    excluded = catalog.get("excluded_repos") or {}
    if repo_name in excluded:
        raise ValueError(f"Refusing to modify excluded repo '{repo_name}': {excluded[repo_name]}")


def build_ruleset_payload(catalog: dict[str, Any], repo_entry: dict[str, Any]) -> dict[str, Any] | None:
    """Construct the canonical GitHub Repository Ruleset REST API payload for a repo."""
    assert_not_excluded(catalog, repo_entry["name"])
    tier_cfg = catalog["tiers"][repo_entry["tier"]]
    if not tier_cfg.get("ruleset"):
        return None

    rules: list[dict[str, Any]] = [
        {"type": "deletion"},
        {"type": "non_fast_forward"},
        {"type": "required_linear_history"},
        {"type": "required_signatures"},
        {
            "type": "pull_request",
            "parameters": {
                "required_approving_review_count": 0,
                "dismiss_stale_reviews_on_push": False,
                "require_code_owner_review": False,
                "require_last_push_approval": False,
                "required_review_thread_resolution": bool(tier_cfg.get("require_thread_resolution", False)),
                "require_extra_approval_for_unattributed_changes": False,
                "allowed_merge_methods": ["squash"],
            },
        },
    ]

    checks = repo_entry.get("required_status_checks") or []
    if checks:
        integration_id = int(catalog["github_actions_integration_id"])
        rules.append(
            {
                "type": "required_status_checks",
                "parameters": {
                    "strict_required_status_checks_policy": True,
                    "do_not_enforce_on_create": False,
                    "required_status_checks": [
                        {"context": ctx, "integration_id": integration_id} for ctx in checks
                    ],
                },
            }
        )

    if tier_cfg.get("copilot_code_review"):
        rules.append(
            {
                "type": "copilot_code_review",
                "parameters": {
                    "review_on_push": bool(tier_cfg.get("review_on_push", True)),
                    "review_draft_pull_requests": bool(tier_cfg.get("review_draft_pull_requests", True)),
                },
            }
        )

    return {
        "name": catalog["ruleset_name"],
        "target": "branch",
        "enforcement": "active",
        "conditions": {
            "ref_name": {
                "include": ["~DEFAULT_BRANCH"],
                "exclude": [],
            }
        },
        "bypass_actors": [],
        "rules": rules,
    }


def build_hygiene_patch(catalog: dict[str, Any], repo_entry: dict[str, Any]) -> dict[str, Any]:
    """Construct the PATCH /repos/{owner}/{repo} payload for repository hygiene settings."""
    assert_not_excluded(catalog, repo_entry["name"])
    tier_cfg = catalog["tiers"][repo_entry["tier"]]
    patch: dict[str, Any] = {
        "delete_branch_on_merge": bool(tier_cfg.get("delete_branch_on_merge", True)),
        "allow_update_branch": bool(tier_cfg.get("allow_update_branch", True)),
    }
    if tier_cfg.get("squash_only"):
        patch["allow_merge_commit"] = False
        patch["allow_squash_merge"] = True
        patch["allow_rebase_merge"] = False
    elif tier_cfg.get("allow_squash_merge"):
        patch["allow_squash_merge"] = True

    if repo_entry["tier"] != "private_baseline":
        patch["allow_auto_merge"] = bool(tier_cfg.get("allow_auto_merge", True))

    if tier_cfg.get("secret_scanning"):
        patch["security_and_analysis"] = {
            "secret_scanning": {"status": "enabled"},
            "secret_scanning_push_protection": {"status": "enabled"},
        }
    return patch


def compute_repo_drift(
    catalog: dict[str, Any],
    repo_entry: dict[str, Any],
    live_repo: dict[str, Any],
    live_rulesets: list[dict[str, Any]],
    has_classic_bp: bool,
) -> list[str]:
    """Compare live GitHub API state against catalog expectations and return drift findings."""
    findings: list[str] = []
    tier_cfg = catalog["tiers"][repo_entry["tier"]]

    if live_repo.get("delete_branch_on_merge") is not bool(tier_cfg.get("delete_branch_on_merge", True)):
        findings.append("delete_branch_on_merge mismatch")
    if live_repo.get("allow_update_branch") is not bool(tier_cfg.get("allow_update_branch", True)):
        findings.append("allow_update_branch mismatch")

    if tier_cfg.get("squash_only"):
        if live_repo.get("allow_merge_commit") or live_repo.get("allow_rebase_merge") or not live_repo.get("allow_squash_merge"):
            findings.append("merge methods not squash-only")
    elif tier_cfg.get("allow_squash_merge") and not live_repo.get("allow_squash_merge"):
        findings.append("allow_squash_merge disabled")

    if repo_entry["tier"] != "private_baseline":
        if live_repo.get("allow_auto_merge") is not bool(tier_cfg.get("allow_auto_merge", True)):
            findings.append("allow_auto_merge mismatch")

    sec = live_repo.get("security_and_analysis") or {}
    if tier_cfg.get("secret_scanning"):
        if (sec.get("secret_scanning") or {}).get("status") != "enabled":
            findings.append("secret_scanning disabled")
        if (sec.get("secret_scanning_push_protection") or {}).get("status") != "enabled":
            findings.append("secret_scanning_push_protection disabled")
    if tier_cfg.get("dependabot_security_updates"):
        if (sec.get("dependabot_security_updates") or {}).get("status") != "enabled":
            findings.append("dependabot_security_updates disabled")

    expected_ruleset = build_ruleset_payload(catalog, repo_entry)
    if expected_ruleset is not None:
        if has_classic_bp:
            findings.append("legacy classic branch protection still active")
        matching = [rs for rs in live_rulesets if rs.get("name") == catalog["ruleset_name"]]
        if not matching:
            findings.append(f"missing ruleset '{catalog['ruleset_name']}'")
        else:
            rs = matching[0]
            if rs.get("enforcement") != "active":
                findings.append(f"ruleset enforcement={rs.get('enforcement')}")
            if rs.get("bypass_actors"):
                findings.append("ruleset bypass_actors non-empty")
            findings.extend(_diff_ruleset_rules(expected_ruleset["rules"], rs.get("rules") or []))
    return findings


def _diff_ruleset_rules(expected_rules: list[dict[str, Any]], actual_rules: list[dict[str, Any]]) -> list[str]:
    findings: list[str] = []
    actual_by_type = {r["type"]: r for r in actual_rules}
    expected_by_type = {r["type"]: r for r in expected_rules}

    for rtype, exp in expected_by_type.items():
        if rtype not in actual_by_type:
            findings.append(f"missing rule '{rtype}'")
            continue
        act = actual_by_type[rtype]
        if rtype == "pull_request":
            ep = exp["parameters"]
            ap = act.get("parameters") or {}
            for key in (
                "required_approving_review_count",
                "required_review_thread_resolution",
                "allowed_merge_methods",
            ):
                if ap.get(key) != ep.get(key):
                    findings.append(f"pull_request.{key} mismatch ({ap.get(key)} != {ep.get(key)})")
        elif rtype == "copilot_code_review":
            ep = exp["parameters"]
            ap = act.get("parameters") or {}
            for key in ("review_on_push", "review_draft_pull_requests"):
                if ap.get(key) != ep.get(key):
                    findings.append(f"copilot_code_review.{key} mismatch")
        elif rtype == "required_status_checks":
            ep = exp["parameters"]
            ap = act.get("parameters") or {}
            if ap.get("strict_required_status_checks_policy") is not True:
                findings.append("required_status_checks.strict mismatch")
            exp_ctxs = sorted(c["context"] for c in ep["required_status_checks"])
            act_ctxs = sorted(c["context"] for c in (ap.get("required_status_checks") or []))
            if exp_ctxs != act_ctxs:
                findings.append(f"required_status_checks contexts mismatch (actual={len(act_ctxs)} expected={len(exp_ctxs)})")

    if "copilot_code_review" not in expected_by_type and "copilot_code_review" in actual_by_type:
        findings.append("unexpected copilot_code_review rule")
    return findings


def compute_workflow_audit_findings(
    workflow_entry: dict[str, Any],
    live_workflows: list[dict[str, Any]],
    workflow_source_text: str | None,
) -> list[str]:
    """Compare a registered automated_sync_workflows entry against live GitHub Actions state and YAML source."""
    findings: list[str] = []
    expected_path = workflow_entry["workflow_path"]
    matching_workflows = [
        workflow_item for workflow_item in live_workflows if workflow_item.get("path") == expected_path
    ]
    if not matching_workflows:
        findings.append(f"missing GitHub Actions workflow '{expected_path}'")
    else:
        workflow_state = matching_workflows[0].get("state")
        if workflow_state != "active":
            findings.append(f"workflow state={workflow_state} (expected active)")

    if workflow_source_text is None:
        findings.append(f"unable to read workflow YAML '{expected_path}' from default branch")
        return findings

    expected_cron = workflow_entry["schedule_utc"]
    cron_pattern = re.compile(rf"^\s*-\s*cron:\s*['\"]{re.escape(expected_cron)}['\"]\s*$", re.MULTILINE)
    if not cron_pattern.search(workflow_source_text):
        findings.append(f"cron schedule mismatch (expected '{expected_cron}')")

    if workflow_entry.get("auto_merge") and "--auto --squash --delete-branch" not in workflow_source_text:
        findings.append("auto_merge=true declared in catalog but workflow YAML lacks '--auto --squash --delete-branch'")

    return findings


def _public_http_get_text(request_url: str, accept_header: str) -> tuple[int, str, str]:
    headers = {
        "Accept": accept_header,
        "User-Agent": "coralstay-github-governance-audit/1.0",
    }
    auth_token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"
    http_request = urllib.request.Request(request_url, headers=headers)
    try:
        with urllib.request.urlopen(http_request, timeout=15) as http_response:
            return http_response.status, http_response.read().decode("utf-8"), ""
    except urllib.error.HTTPError as http_error:
        return http_error.code, "", str(http_error)
    except urllib.error.URLError as url_error:
        return 0, "", str(url_error)


def _fetch_public_workflow_state(
    owner: str,
    repo_name: str,
    default_branch: str,
    workflow_path: str,
) -> tuple[list[dict[str, Any]], str | None, str | None]:
    workflows_url = f"https://api.github.com/repos/{owner}/{repo_name}/actions/workflows?per_page=100"
    api_status, api_body, api_error = _public_http_get_text(workflows_url, "application/vnd.github+json")
    if api_status != 200:
        return [], None, f"GET {workflows_url} failed (status={api_status}): {api_error}"
    live_workflows = json.loads(api_body).get("workflows") or []

    raw_url = f"https://raw.githubusercontent.com/{owner}/{repo_name}/{default_branch}/{workflow_path}"
    raw_status, raw_body, _ = _public_http_get_text(raw_url, "text/plain")
    workflow_source_text = raw_body if raw_status == 200 else None
    return live_workflows, workflow_source_text, None


def cmd_audit_workflows(catalog: dict[str, Any], repo_filter: str | None) -> int:
    owner = catalog["owner"]
    repos_by_name = {repo_item["name"]: repo_item for repo_item in catalog.get("repos") or []}
    registered_workflows = [
        entry
        for entry in catalog.get("automated_sync_workflows") or []
        if repo_filter is None or entry["repo"] == repo_filter
    ]
    if repo_filter and not registered_workflows:
        print(f"ERROR: no automated_sync_workflows registered for repo '{repo_filter}'", file=sys.stderr)
        return 2

    drift_workflows = 0
    for workflow_entry in registered_workflows:
        repo_name = workflow_entry["repo"]
        workflow_path = workflow_entry["workflow_path"]
        default_branch = repos_by_name[repo_name].get("default_branch", "main")
        live_workflows, workflow_source_text, fetch_error = _fetch_public_workflow_state(
            owner, repo_name, default_branch, workflow_path
        )
        if fetch_error is not None:
            drift_workflows += 1
            print(f"DRIFT  {repo_name:24s} {workflow_path:46s} -> {fetch_error}")
            continue
        findings = compute_workflow_audit_findings(workflow_entry, live_workflows, workflow_source_text)
        if findings:
            drift_workflows += 1
            print(f"DRIFT  {repo_name:24s} {workflow_path:46s} -> {'; '.join(findings)}")
        else:
            schedule_kst = workflow_entry.get("schedule_kst") or workflow_entry["schedule_utc"]
            print(f"OK     {repo_name:24s} {workflow_path:46s} [{schedule_kst}]")

    print(
        f"\nWORKFLOW_AUDIT_SUMMARY checked={len(registered_workflows)} drift_workflows={drift_workflows}"
    )
    return 0 if drift_workflows == 0 else 1


def _gh_api(method: str, endpoint: str, payload: dict[str, Any] | None = None) -> tuple[int, str, str]:
    cmd = ["gh", "api", "-X", method, endpoint]
    input_data = None
    if payload is not None:
        cmd.extend(["--input", "-"])
        input_data = json.dumps(payload)
    proc = subprocess.run(cmd, input=input_data, capture_output=True, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def _fetch_live_state(owner: str, repo_entry: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]], bool]:
    name = repo_entry["name"]
    branch = repo_entry.get("default_branch", "main")
    rc, out, err = _gh_api("GET", f"repos/{owner}/{name}")
    if rc != 0:
        raise RuntimeError(f"GET repos/{owner}/{name} failed: {err.strip()}")
    live_repo = json.loads(out)

    bp_rc, _, _ = _gh_api("GET", f"repos/{owner}/{name}/branches/{branch}/protection")
    has_classic_bp = bp_rc == 0

    rs_rc, rs_out, _ = _gh_api("GET", f"repos/{owner}/{name}/rulesets")
    live_rulesets: list[dict[str, Any]] = []
    if rs_rc == 0:
        for summary in json.loads(rs_out):
            d_rc, d_out, _ = _gh_api("GET", f"repos/{owner}/{name}/rulesets/{summary['id']}")
            if d_rc == 0:
                live_rulesets.append(json.loads(d_out))
    return live_repo, live_rulesets, has_classic_bp


def cmd_audit(catalog: dict[str, Any], repo_filter: str | None) -> int:
    owner = catalog["owner"]
    targets = [r for r in catalog["repos"] if repo_filter is None or r["name"] == repo_filter]
    if repo_filter and not targets:
        print(f"ERROR: repo '{repo_filter}' not found in managed catalog", file=sys.stderr)
        return 2

    def check_one(entry: dict[str, Any]) -> tuple[str, str, list[str]]:
        live_repo, live_rulesets, has_bp = _fetch_live_state(owner, entry)
        drift = compute_repo_drift(catalog, entry, live_repo, live_rulesets, has_bp)
        return entry["name"], entry["tier"], drift

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(check_one, targets))

    drift_repos = 0
    for name, tier, findings in results:
        if findings:
            drift_repos += 1
            print(f"DRIFT  {name:36s} [{tier:18s}] -> {'; '.join(findings)}")
        else:
            print(f"OK     {name:36s} [{tier:18s}]")

    if repo_filter is None:
        rc, out, err = _gh_api("GET", f"users/{owner}/repos?per_page=100&type=owner")
        if rc == 0:
            remote_names = {r["name"] for r in json.loads(out)}
            known_names = {r["name"] for r in catalog["repos"]} | set((catalog.get("excluded_repos") or {}).keys())
            untracked = sorted(remote_names - known_names)
            if untracked:
                print(f"WARN   untracked remote repos not in catalog: {untracked}")
                drift_repos += len(untracked)

    print(f"\nAUDIT_SUMMARY checked={len(results)} drift_repos={drift_repos} excluded={len(catalog.get('excluded_repos') or {})}")
    return 0 if drift_repos == 0 else 1


def cmd_apply_hygiene(catalog: dict[str, Any], repo_filter: str | None, execute: bool) -> int:
    owner = catalog["owner"]
    targets = [r for r in catalog["repos"] if repo_filter is None or r["name"] == repo_filter]
    errors = 0
    for entry in targets:
        name = entry["name"]
        tier_cfg = catalog["tiers"][entry["tier"]]
        patch = build_hygiene_patch(catalog, entry)
        dep_sec = bool(tier_cfg.get("dependabot_security_updates"))
        if not execute:
            print(f"DRY-RUN HYGIENE {name:36s} patch={json.dumps(patch, ensure_ascii=False)} dependabot_sec={dep_sec}")
            continue
        rc, _, err = _gh_api("PATCH", f"repos/{owner}/{name}", patch)
        if rc != 0:
            print(f"ERR  HYGIENE {name}: {err.strip()}", file=sys.stderr)
            errors += 1
            continue
        if dep_sec:
            _gh_api("PUT", f"repos/{owner}/{name}/vulnerability-alerts")
            d_rc, _, d_err = _gh_api("PUT", f"repos/{owner}/{name}/automated-security-fixes")
            if d_rc != 0:
                print(f"WARN DEPENDABOT_SEC {name}: {d_err.strip()}", file=sys.stderr)
        print(f"OK   HYGIENE {name}")
    return 0 if errors == 0 else 1


def cmd_apply_rulesets(
    catalog: dict[str, Any],
    repo_filter: str | None,
    execute: bool,
    remove_classic_bp: bool,
) -> int:
    owner = catalog["owner"]
    targets = [r for r in catalog["repos"] if repo_filter is None or r["name"] == repo_filter]
    errors = 0
    for entry in targets:
        name = entry["name"]
        payload = build_ruleset_payload(catalog, entry)
        if payload is None:
            continue
        if not execute:
            rule_types = [r["type"] for r in payload["rules"]]
            print(f"DRY-RUN RULESET {name:36s} rules={rule_types} remove_classic_bp={remove_classic_bp}")
            continue

        rs_rc, rs_out, rs_err = _gh_api("GET", f"repos/{owner}/{name}/rulesets")
        if rs_rc != 0:
            print(f"ERR  RULESET_LIST {name}: {rs_err.strip()}", file=sys.stderr)
            errors += 1
            continue
        existing = [x for x in json.loads(rs_out) if x.get("name") == catalog["ruleset_name"]]
        if existing:
            rid = existing[0]["id"]
            rc, out, err = _gh_api("PUT", f"repos/{owner}/{name}/rulesets/{rid}", payload)
            action = f"UPDATED({rid})"
        else:
            rc, out, err = _gh_api("POST", f"repos/{owner}/{name}/rulesets", payload)
            action = "CREATED"
        if rc != 0:
            print(f"ERR  RULESET {name}: {err.strip()}", file=sys.stderr)
            errors += 1
            continue
        created = json.loads(out)
        if created.get("enforcement") != "active":
            print(f"ERR  RULESET_INACTIVE {name}: enforcement={created.get('enforcement')}", file=sys.stderr)
            errors += 1
            continue

        bp_note = "classic-bp-kept"
        if remove_classic_bp:
            branch = entry.get("default_branch", "main")
            bp_rc, _, _ = _gh_api("GET", f"repos/{owner}/{name}/branches/{branch}/protection")
            if bp_rc == 0:
                del_rc, _, del_err = _gh_api("DELETE", f"repos/{owner}/{name}/branches/{branch}/protection")
                if del_rc == 0:
                    bp_note = "classic-bp-removed"
                else:
                    print(f"ERR  CLASSIC_BP_DELETE {name}: {del_err.strip()}", file=sys.stderr)
                    errors += 1
                    continue
            else:
                bp_note = "no-classic-bp"
        print(f"OK   RULESET {name:36s} {action} id={created.get('id')} {bp_note}")
    return 0 if errors == 0 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit and sync coralstay GitHub governance from rulesets/catalog.json.")
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG_PATH, help="Path to rulesets/catalog.json")
    parser.add_argument("--repo", default=None, help="Filter to a single managed repository name")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--audit", action="store_true", help="Compare live GitHub state against catalog.json")
    mode.add_argument(
        "--audit-workflows",
        action="store_true",
        help="Verify registered automated_sync_workflows are active and match catalog cron/auto-merge",
    )
    mode.add_argument("--apply-hygiene", action="store_true", help="Plan or apply repository hygiene settings")
    mode.add_argument("--apply-rulesets", action="store_true", help="Plan or apply repository rulesets")
    parser.add_argument("--execute", action="store_true", help="Actually execute remote writes (default is dry-run)")
    parser.add_argument(
        "--remove-classic-bp",
        action="store_true",
        help="Delete legacy Classic Branch Protection after verifying the active Ruleset",
    )
    args = parser.parse_args(argv)
    catalog = load_catalog(args.catalog)

    if args.audit:
        return cmd_audit(catalog, args.repo)
    if args.audit_workflows:
        return cmd_audit_workflows(catalog, args.repo)
    if args.apply_hygiene:
        return cmd_apply_hygiene(catalog, args.repo, args.execute)
    return cmd_apply_rulesets(catalog, args.repo, args.execute, args.remove_classic_bp)


if __name__ == "__main__":
    raise SystemExit(main())
