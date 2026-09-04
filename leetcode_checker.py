#!/usr/bin/env python3
"""
Checks whether a list of LeetCode usernames have solved a list of LeetCode
problems, using LeetCode's public (unauthenticated) GraphQL endpoint.

Limitation: LeetCode does not expose a public API for a user's full solve
history. The only unauthenticated per-user data available is each user's
last 20 accepted submissions (across ALL problems, not just the ones you're
checking). If a user solved a target problem long ago and has since solved
20+ other problems, it will show up as "Not found in recent AC" rather than
a definitive "Not Solved". See README.md for details.
"""

import argparse
import csv
import json
import sys
import time
import urllib.request
import urllib.error

GRAPHQL_URL = "https://leetcode.com/graphql"
HEADERS = {
    "Content-Type": "application/json",
    "Referer": "https://leetcode.com",
    "User-Agent": "Mozilla/5.0 (compatible; leetcode-checker/1.0)",
}

PROFILE_QUERY = """
query userProfile($username: String!) {
  matchedUser(username: $username) {
    username
  }
  recentAcSubmissionList(username: $username, limit: 20) {
    titleSlug
  }
}
"""


def slugify(text):
    return text.strip().lower().replace(" ", "-")


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]


def graphql_request(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(GRAPHQL_URL, data=body, headers=HEADERS, method="POST")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_user_recent_solves(username):
    """
    Returns:
      (exists, set_of_recent_solved_slugs, error_message)
    """
    try:
        data = graphql_request(PROFILE_QUERY, {"username": username})
    except urllib.error.URLError as e:
        return None, set(), f"Network error: {e}"
    except json.JSONDecodeError as e:
        return None, set(), f"Bad response: {e}"

    if data.get("errors"):
        messages = [err.get("message", "unknown error") for err in data["errors"]]
        if any("does not exist" in m.lower() for m in messages):
            return False, set(), "User not found"
        return None, set(), "; ".join(messages)

    matched = data.get("data", {}).get("matchedUser")
    if matched is None:
        return False, set(), "User not found"

    submissions = data.get("data", {}).get("recentAcSubmissionList") or []
    solved_slugs = {s["titleSlug"] for s in submissions}
    return True, solved_slugs, None


def main():
    parser = argparse.ArgumentParser(
        description="Check whether LeetCode usernames have recently solved given problems."
    )
    parser.add_argument("--usernames-file", default="usernames.txt", help="Path to file with one LeetCode username per line")
    parser.add_argument("--problems-file", default="problems.txt", help="Path to file with one LeetCode problem title-slug per line")
    parser.add_argument("--output", default="results.csv", help="Path to write the output CSV")
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds to wait between requests (be polite to LeetCode's API)")
    args = parser.parse_args()

    usernames = read_lines(args.usernames_file)
    problems = [slugify(p) for p in read_lines(args.problems_file)]

    if not usernames:
        sys.exit(f"No usernames found in {args.usernames_file}")
    if not problems:
        sys.exit(f"No problems found in {args.problems_file}")

    rows = []
    for i, username in enumerate(usernames):
        print(f"[{i + 1}/{len(usernames)}] Checking {username}...", file=sys.stderr)
        exists, solved_slugs, error = fetch_user_recent_solves(username)

        if exists is None:
            result = f"ERROR: {error}"
        elif exists is False:
            result = "USER NOT FOUND"
        else:
            missing = [p for p in problems if p not in solved_slugs]
            if not missing:
                result = f"{len(problems)}/{len(problems)}"
            else:
                result = "Missing: " + ", ".join(missing)
        rows.append({"username": username, "result": result})

        if i < len(usernames) - 1:
            time.sleep(args.delay)

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["username", "result"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote results for {len(usernames)} user(s) x {len(problems)} problem(s) to {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
