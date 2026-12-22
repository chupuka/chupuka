import json
import os
import re
import urllib.request
from datetime import date, timedelta

API = "https://api.github.com"
UA = "chupuka-profile-generator"
TIMEOUT = 15
LANGUAGE_LABELS = {"PLpgSQL": "PostgreSQL", "Jupyter Notebook": "Jupyter"}


def api_get(url, token=None):
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return json.loads(response.read().decode("utf-8")), response.headers


def fetch_text(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read().decode("utf-8", "replace")


def fetch_user(username, token):
    data, _ = api_get(f"{API}/users/{username}", token)
    return data


def fetch_repos(username, token):
    repos = []
    for page in range(1, 4):
        batch, _ = api_get(f"{API}/users/{username}/repos?per_page=100&type=owner&sort=updated&page={page}", token)
        if not isinstance(batch, list):
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
    return repos


def fetch_events(username, token):
    events = []
    for page in range(1, 4):
        batch, _ = api_get(f"{API}/users/{username}/events/public?per_page=100&page={page}", token)
        if not isinstance(batch, list):
            break
        events.extend(batch)
        if len(batch) < 100:
            break
    return events


def fetch_commits(repos, token):
    total = 0
    fetched = 0
    failures = 0
    for repo in repos:
        if repo.get("fork"):
            continue
        full = repo.get("full_name")
        if not full:
            continue
        try:
            data, headers = api_get(f"{API}/repos/{full}/commits?per_page=1", token)
        except Exception:
            failures += 1
            continue
        fetched += 1
        link = headers.get("Link") or ""
        match = re.search(r'[?&]page=(\d+)>;\s*rel="last"', link)
        if match:
            total += int(match.group(1))
        elif isinstance(data, list) and data:
            total += 1
    if repos and (fetched == 0 or failures > 0):
        raise RuntimeError("incomplete commits data")
    return total


def fetch_languages(repos, token):
    totals = {}
    failures = 0
    for repo in repos:
        if repo.get("fork"):
            continue
        full = repo.get("full_name")
        url = repo.get("languages_url") or f"{API}/repos/{full}/languages"
        try:
            languages, _ = api_get(url, token)
        except Exception:
            failures += 1
            continue
        if not isinstance(languages, dict):
            failures += 1
            continue
        for name, size in languages.items():
            totals[name] = totals.get(name, 0) + int(size)
    if repos and failures > 0:
        raise RuntimeError("incomplete languages data")
    return totals


def fetch_contributions(username):
    html = fetch_text(f"https://github.com/users/{username}/contributions")
    cells = re.findall(r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="([^"]+)"', html)
    id_to_date = {cell_id: day for day, cell_id in cells}
    if not id_to_date:
        raise RuntimeError("contribution cells not found")
    counts = {day: 0 for day in id_to_date.values()}
    for cell_id, label in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        day = id_to_date.get(cell_id)
        if not day:
            continue
        match = re.search(r'(\d[\d,]*)\s+contributions?\s+on', label)
        counts[day] = int(match.group(1).replace(",", "")) if match else 0
    return counts


def row_index(day):
    return (day.weekday() + 1) % 7


def level_for(value, best):
    if value <= 0:
        return 0
    ratio = value / best if best else 0
    if ratio <= 0.10:
        return 1
    if ratio <= 0.28:
        return 2
    if ratio <= 0.55:
        return 3
    return 4


def grid_from_values(values):
    best = max((value for column in values for value in column), default=0)
    levels = [[level_for(value, best) for value in column] for column in values]
    active = sum(1 for column in values for value in column if value > 0)
    return {"grid": levels, "active_days": active, "best_day": best}


def calendar_grid(contributions, event_days, weeks):
    days = sorted(set(contributions) | set(event_days))
    start = date.fromisoformat(days[0])
    end = date.fromisoformat(days[-1])
    offset = row_index(start)
    columns = ((end - start).days + offset) // 7 + 1
    values = [[0] * 7 for _ in range(columns)]
    for iso in days:
        day = date.fromisoformat(iso)
        column = ((day - start).days + offset) // 7
        row = row_index(day)
        if 0 <= column < columns:
            values[column][row] = max(contributions.get(iso, 0), event_days.get(iso, 0))
    if columns < weeks:
        values = [[0] * 7 for _ in range(weeks - columns)] + values
    elif columns > weeks:
        values = values[-weeks:]
    return grid_from_values(values)


def events_grid(event_days, weeks):
    end = date.fromisoformat(max(event_days)) if event_days else date.today()
    end_row = row_index(end)
    start = end - timedelta(days=(weeks - 1) * 7 + end_row)
    values = [[0] * 7 for _ in range(weeks)]
    for iso, count in event_days.items():
        day = date.fromisoformat(iso)
        column = (day - start).days // 7
        row = row_index(day)
        if 0 <= column < weeks:
            values[column][row] = count
    return grid_from_values(values)


def synthetic_grid(weeks, seed):
    state = (int(seed) * 1103515245 + 12345) & 0x7FFFFFFF
    values = [[0] * 7 for _ in range(weeks)]
    for column in range(weeks):
        for row in range(7):
            state = (state * 1103515245 + 12345) & 0x7FFFFFFF
            roll = (state >> 16) % 100
            if row < 5 and roll < 34:
                state = (state * 1103515245 + 12345) & 0x7FFFFFFF
                values[column][row] = 1 + ((state >> 16) % 9)
    return grid_from_values(values)


def display_languages(totals):
    ordered = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    names = []
    for name, _ in ordered:
        label = LANGUAGE_LABELS.get(name, name)
        if label not in names:
            names.append(label)
        if len(names) >= 6:
            break
    return names


def fetch_github(config):
    username = config["profile"]["username"]
    fallback = config["github"]["fallback"]
    weeks = int(config.get("activity", {}).get("weeks", 53))
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    live = set()

    def safe(label, fn, default):
        try:
            value = fn()
            live.add(label)
            return value
        except Exception as exc:
            print(f"warning: {label}: {exc}")
            return default

    user = safe("user", lambda: fetch_user(username, token), {})
    repos = safe("repos", lambda: fetch_repos(username, token), [])
    events = safe("events", lambda: fetch_events(username, token), [])
    contributions = safe("contributions", lambda: fetch_contributions(username), {})
    if repos:
        commits = safe("commits", lambda: fetch_commits(repos, token), fallback["commits"])
        language_totals = safe("languages", lambda: fetch_languages(repos, token), {})
    else:
        commits = fallback["commits"]
        language_totals = {}
    if user:
        repo_count = int(user.get("public_repos", len(repos) or fallback["repos"]))
        followers = int(user.get("followers", fallback["followers"]))
    elif "repos" in live:
        repo_count = len(repos)
        followers = fallback["followers"]
    else:
        repo_count = fallback["repos"]
        followers = fallback["followers"]
    stars = sum(int(repo.get("stargazers_count", 0)) for repo in repos if not repo.get("fork")) if "repos" in live else fallback["stars"]
    event_days = {}
    for event in events:
        day = str(event.get("created_at", ""))[:10]
        if len(day) == 10:
            event_days[day] = event_days.get(day, 0) + 1
    events_count = len(events) if "events" in live else fallback["events"]
    contributions_total = sum(contributions.values()) if "contributions" in live else fallback["contributions"]
    if "contributions" in live and contributions:
        activity = calendar_grid(contributions, event_days, weeks)
    elif event_days:
        activity = events_grid(event_days, weeks)
    else:
        activity = synthetic_grid(weeks, fallback.get("seed", 7))
    languages = display_languages(language_totals) if language_totals else list(fallback.get("languages", []))
    return {
        "repos": repo_count,
        "stars": stars,
        "followers": followers,
        "commits": int(commits),
        "events": int(events_count),
        "contributions": int(contributions_total),
        "active_days": activity["active_days"],
        "best_day": activity["best_day"],
        "grid": activity["grid"],
        "languages": languages,
        "live": sorted(live),
    }