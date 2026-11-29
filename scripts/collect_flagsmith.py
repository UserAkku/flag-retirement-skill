#!/usr/bin/env python3
"""Collect a small, explicitly incomplete read-only Flagsmith CLI observation."""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from urllib.parse import urlsplit, parse_qs, urlencode


def override_count(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, list):
        return len(value)
    if isinstance(value, dict) and type(value.get("count")) is int and value["count"] >= 0:
        return value["count"]
    return None


def valid_api_url(value):
    try:
        # urlsplit normalizes away some leading/control characters. Reject them
        # before parsing so the validated URL is exactly the one passed to CLI.
        if not isinstance(value, str) or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value):
            return False
        parsed = urlsplit(value)
        parsed.port  # Validate numeric port syntax and range, even for HTTPS.
        hostname = parsed.hostname
        if not hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            return False
        # Reject whitespace and characters outside DNS/punycode/IPv6-literal
        # hostnames; urlsplit alone accepts e.g. a leading space.
        if hostname != "::1" and not re.fullmatch(r"[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?", hostname):
            return False
        if parsed.scheme == "https":
            return True
        return parsed.scheme == "http" and hostname in ("localhost", "127.0.0.1", "::1")
    except ValueError:
        return False


def collect(feature, env=None, timeout=30, extended=False):
    """Read two CLI responses; never emit the target name, environment or raw errors."""
    env = dict(os.environ if env is None else env)
    unknown = ["scope outside the selected environment", "all users and applications",
               "flag purpose and intended behavior", "inbound and outbound dependencies",
               "active experiments", "pending and scheduled changes", "code references and deployed revisions",
               "whether an override count is complete or current"]
    result = {"status": "unavailable", "source": "Flagsmith CLI feature get and flag get",
              "observed_at_utc": datetime.now(timezone.utc).isoformat(), "observations": {},
              "unknown": unknown, "blockers": ["Partial observations are not a cleanup or archive decision."]}

    def fail(message):
        result["blockers"].append(message)
        return result

    if not isinstance(feature, str) or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_-]{0,127}", feature):
        return fail("A single literal feature name containing letters, digits, underscores or hyphens is required.")
    api_url = env.get("FLAGSMITH_API_URL", "")
    if not valid_api_url(api_url):
        return fail("Set FLAGSMITH_API_URL to HTTPS, or HTTP on a local host, without embedded credentials or query parameters.")
    if not env.get("FLAGSMITH_PROJECT") or not env.get("FLAGSMITH_ENVIRONMENT"):
        return fail("Set both the project and environment context before collecting evidence.")
    cli = shutil.which(env.get("FLAG_RETIREMENT_CLI", "flagsmith"), path=env.get("PATH"))
    if not cli:
        return fail("Flagsmith CLI was not found.")

    def get(kind):
        try:
            response = subprocess.run([cli, "--no-input", "--json", "--api-url", api_url,
                                       "--project", env["FLAGSMITH_PROJECT"], "--environment", env["FLAGSMITH_ENVIRONMENT"],
                                       kind, "get", feature],
                                      env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, text=True, timeout=timeout, check=False)
            if response.returncode != 0:
                return None
            data = json.loads(response.stdout)
            return data if isinstance(data, dict) else None
        except (OSError, subprocess.TimeoutExpired, UnicodeError, ValueError):
            return None

    feature_data = get("feature")
    if feature_data is None:
        return fail("Feature read failed or returned unexpected JSON; inspect access and CLI version privately.")
    if feature_data.get("name") != feature:
        return fail("Feature response did not match the requested literal name.")
    # Record explicit unsupported feature signals without echoing remote values.
    # A standard type or empty variant list is never proof of boolean coverage.
    if feature_data.get("type") == "multivariate" or (
            isinstance(feature_data.get("variants"), list) and feature_data["variants"]):
        result["observations"]["reported_multivariate_configuration"] = True
        result["blockers"].append("A multivariate configuration was reported; automatic boolean cleanup is blocked.")
    if feature_data.get("default_value") is not None:
        result["observations"]["reported_non_null_feature_value"] = True
        result["blockers"].append("A non-null feature value was reported; value usage requires investigation.")
    flag_data = get("flag")
    if flag_data is None:
        return fail("Environment flag read failed or returned unexpected JSON; inspect access and CLI version privately.")
    returned_feature = flag_data.get("feature")
    if isinstance(returned_feature, str):
        matched = returned_feature == feature
    elif type(returned_feature) is int and type(feature_data.get("id")) is int:
        matched = returned_feature == feature_data["id"]
    elif isinstance(returned_feature, dict) and isinstance(returned_feature.get("name"), str):
        matched = returned_feature["name"] == feature
        if "id" in returned_feature:
            matched = (matched and type(returned_feature["id"]) is int and type(feature_data.get("id")) is int
                       and returned_feature["id"] == feature_data["id"])
    else:
        return fail("Environment flag target could not be verified from the response.")
    if not matched:
        return fail("Environment flag response did not match the requested feature.")
    if flag_data.get("feature_state_value") is not None or flag_data.get("value") is not None:
        result["observations"]["reported_non_null_environment_value"] = True
        result["blockers"].append("A non-null environment value was reported; boolean-only cleanup requires investigation.")
    if feature_data.get("is_archived") is True:
        result["observations"]["reported_archived"] = True
        result["blockers"].append("The feature is already archived; reassess its lifecycle rather than proposing ordinary cleanup.")
    result["status"] = "partial"
    result["observations"]["feature_response_name_matched"] = True
    result["observations"]["flag_response_feature_matched"] = True
    enabled = flag_data.get("enabled")
    if type(enabled) is bool:
        result["observations"]["selected_environment_default_enabled"] = enabled
    else:
        result["unknown"].append("selected environment default enabled state")
    for field in ("identity_overrides", "segment_overrides"):
        count = override_count(flag_data.get(field))
        if count is None:
            result["unknown"].append(field + " count")
        else:
            result["observations"]["reported_" + field + "_count"] = count
            if count > 0:
                result["blockers"].append("A reported " + field + " count is nonzero; automatic cleanup is blocked.")
    result["blockers"].append("Zero or missing override counts do not establish complete coverage.")
    if extended:
        feature_id = feature_data.get("id")
        environment = env["FLAGSMITH_ENVIRONMENT"]
        if type(feature_id) is not int or feature_id <= 0 or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", environment):
            result["blockers"].append("Extended API reads require a verified numeric feature ID and literal environment identifier.")
            return result
        prefix = f"/api/v1/environments/{environment}"

        def read_api(path):
            try:
                response = subprocess.run([cli, "--no-input", "--json", "--api-url", api_url,
                                           "--project", env["FLAGSMITH_PROJECT"], "--environment", environment,
                                           "api", "-X", "GET", path.lstrip("/")], env=env,
                                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                          text=True, timeout=timeout, check=False)
                if response.returncode != 0:
                    return None
                value = json.loads(response.stdout)
                return value if isinstance(value, dict) else None
            except (OSError, subprocess.TimeoutExpired, UnicodeError, ValueError):
                return None

        # The local OpenAPI schema describes two different live-edge endpoints.
        # Only count returned edges: pending changes and permission coverage remain unknown.
        for direction in ("dependencies", "dependents"):
            page = read_api(f"{prefix}/features/{feature_id}/{direction}/")
            returned = page.get("results") if isinstance(page, dict) else None
            if isinstance(returned, list) and returned:
                result["observations"][f"minimum_returned_live_{direction}_count"] = len(returned)
                result["blockers"].append(f"A reported live {direction} count is nonzero; automatic cleanup is blocked.")
            if (isinstance(page, dict) and isinstance(page.get("results"), list) and
                    "next" in page and page["next"] is None and
                    ("count" not in page or (type(page["count"]) is int and page["count"] >= 0 and page["count"] == len(page["results"])) )):
                count = len(page["results"])
                result["observations"][f"reported_live_{direction}_count"] = count
            else:
                result["unknown"].append(f"returned live {direction} count")
                result["blockers"].append(f"The live {direction} response could not be fully read.")

        # Reconstruct pages ourselves; never send an untrusted next URL to the CLI.
        path = f"{prefix}/experiments/"
        next_page = 1
        visited = set()
        all_experiments = []
        expected_count = None
        complete = False
        for _ in range(100):
            if next_page in visited:
                break
            visited.add(next_page)
            page = read_api(path + "?" + urlencode({"page": next_page, "page_size": 100}))
            # Keep identifiable positive rows even if this page's metadata is
            # malformed or changes its count. Bad metadata blocks completeness,
            # not the independently observed warning about a target experiment.
            if isinstance(page, dict) and isinstance(page.get("results"), list):
                all_experiments.extend(page["results"])
            if not isinstance(page, dict) or type(page.get("count")) is not int or page["count"] < 0 or not isinstance(page.get("results"), list) or "next" not in page:
                break
            if expected_count is None:
                expected_count = page["count"]
            if page["count"] != expected_count:
                break
            next_url = page["next"]
            if next_url is None:
                complete = len(all_experiments) == expected_count
                break
            if not isinstance(next_url, str):
                break
            try:
                u = urlsplit(next_url)
                origin = urlsplit(api_url)
                query = parse_qs(u.query, strict_parsing=True)
                if (u.path != path or u.fragment or u.username or u.password or
                        ((u.scheme or u.netloc) and (u.scheme, u.netloc) != (origin.scheme, origin.netloc)) or
                        set(query) - {"page", "page_size"} or len(query.get("page", [])) != 1 or
                        ("page_size" in query and query["page_size"] != ["100"]) or
                        not re.fullmatch(r"[1-9][0-9]*", query["page"][0])):
                    break
                candidate_page = int(query["page"][0])
                if candidate_page != next_page + 1:
                    break
                next_page = candidate_page
            except (ValueError, TypeError):
                break
        # Preserve an independently identifiable positive even if a later page
        # fails; incomplete pagination remains unknown and is never treated as zero.
        observed_unfinished = any(
            isinstance(row, dict) and type(row.get("id")) is int and row["id"] > 0 and
            isinstance(row.get("feature"), dict) and type(row["feature"].get("id")) is int and
            row["feature"]["id"] == feature_id and isinstance(row.get("status"), str) and
            row["status"] in {"created", "running", "paused"}
            for row in all_experiments
        )
        if observed_unfinished:
            result["blockers"].append("A reported target experiment is not completed; automatic cleanup is blocked.")

        if complete:
            # Reject unrecognised row schemas and status values, rather than skipping them.
            statuses = {"created", "running", "paused", "completed"}
            if all(isinstance(row, dict) and type(row.get("id")) is int and row["id"] > 0 and isinstance(row.get("feature"), dict) and
                   type(row["feature"].get("id")) is int and isinstance(row.get("status"), str) and row["status"] in statuses
                   for row in all_experiments) and len({row["id"] for row in all_experiments}) == len(all_experiments):
                matches = [row for row in all_experiments if row["feature"]["id"] == feature_id]
                pending = sum(row["status"] in {"created", "running", "paused"} for row in matches)
                result["observations"]["reported_target_experiments_count"] = len(matches)
                result["observations"]["reported_target_unfinished_experiments_count"] = pending
            else:
                complete = False
        if not complete:
            result["unknown"].append("fully paginated experiment list")
            result["blockers"].append("Experiments could not be completely inspected.")
        # We cannot independently establish authorization completeness, pending changes, or other environments.
        result["unknown"].append("permissions and coverage of extended API observations")
    return result


def main():
    parser = argparse.ArgumentParser(description="Collect partial read-only Flagsmith observations; not a safety decision.")
    parser.add_argument("feature", help="one literal feature name")
    parser.add_argument("--extended", action="store_true", help="also inspect scoped live dependency edges and experiments")
    args = parser.parse_args()
    result = collect(args.feature, extended=args.extended)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "partial" else 1


if __name__ == "__main__":
    raise SystemExit(main())
