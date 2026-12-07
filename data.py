#!/usr/bin/env python3
"""Saves your contribution calendar (private contributions included) as JSON
for the live 3D city website. The website can't hold a secret token, so the
GitHub Action fetches the data and the page reads this file.

Usage:
  GITHUB_TOKEN=... python data.py <username> [docs/data.json]
"""
import datetime, json, os, sys, urllib.request

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{
date contributionCount contributionLevel}}}}}}"""
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch(username, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": username}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "contribution-city"})
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(f"GitHub API error: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[[d["date"], d["contributionCount"], LEVEL[d["contributionLevel"]]]
              for d in w["contributionDays"]] for w in cal["weeks"]]
    return {"user": username, "total": cal["totalContributions"], "weeks": weeks}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    token = os.environ.get("GITHUB_TOKEN") or sys.exit("Set GITHUB_TOKEN")
    out = sys.argv[2] if len(sys.argv) > 2 else "docs/data.json"
    data = fetch(sys.argv[1], token)
    try:                                    # only touch the file when something changed,
        with open(out) as f:                # so the hourly run doesn't make empty commits
            old = json.load(f)
        if {k: old.get(k) for k in data} == data:
            print("No new contributions")
            return
    except (OSError, ValueError):
        pass
    data["updated"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"Wrote {out}: {data['total']} contributions")


if __name__ == "__main__":
    main()
