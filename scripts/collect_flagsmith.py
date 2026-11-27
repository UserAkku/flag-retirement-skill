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
from urllib.parse import urlsplit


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
        parsed = urlsplit(value)
        if not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            return False
        if parsed.scheme == "https":
            return True
        return parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1", "::1")
    except ValueError:
        return False


def collect(feature, env=None, timeout=30):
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
    return result


def main():
    parser = argparse.ArgumentParser(description="Collect partial read-only Flagsmith observations; not a safety decision.")
    parser.add_argument("feature", help="one literal feature name")
    args = parser.parse_args()
    result = collect(args.feature)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "partial" else 1


if __name__ == "__main__":
    raise SystemExit(main())
