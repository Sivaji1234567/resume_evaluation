import re
from typing import Optional

import httpx

from models import GitHubData

GITHUB_API = "https://api.github.com"
HEADERS = {"Accept": "application/vnd.github+json"}


def extract_username_from_url(github_url: str) -> Optional[str]:
    """Extract GitHub username from a profile URL."""
    match = re.search(r"github\.com/([A-Za-z0-9\-]+)/?$", github_url, re.IGNORECASE)
    return match.group(1) if match else None


async def fetch_github_profile(github_url: str) -> Optional[GitHubData]:
    """
    Fetch GitHub user profile and repository data.
    Returns a GitHubData object, or None if the request fails.
    """
    username = extract_username_from_url(github_url)
    if not username:
        return None

    try:
        async with httpx.AsyncClient(timeout=10.0, headers=HEADERS) as client:
            # Fetch user profile
            user_resp = await client.get(f"{GITHUB_API}/users/{username}")
            if user_resp.status_code != 200:
                return None
            user_data = user_resp.json()

            # Fetch repositories (up to 100, sorted by stars)
            repos_resp = await client.get(
                f"{GITHUB_API}/users/{username}/repos",
                params={"per_page": 100, "sort": "updated"},
            )
            repos = repos_resp.json() if repos_resp.status_code == 200 else []
            print("GGGGGGGGGGGGGGGGGGGGGg",repos)

    except (httpx.RequestError, httpx.TimeoutException):
        return None

    # Aggregate repository stats
    total_stars = sum(r.get("stargazers_count", 0) for r in repos if isinstance(r, dict))
    total_forks = sum(r.get("forks_count", 0) for r in repos if isinstance(r, dict))

    # Count language occurrences across repos
    language_count: dict[str, int] = {}
    for repo in repos:
        if isinstance(repo, dict):
            lang = repo.get("language")
            if lang:
                language_count[lang] = language_count.get(lang, 0) + 1

    top_languages = sorted(language_count, key=lambda k: language_count[k], reverse=True)[:5]

    # Recent activity: any repo updated in the last 6 months
    from datetime import datetime, timezone, timedelta
    cutoff = datetime.now(timezone.utc) - timedelta(days=180)
    recent_activity = any(
        isinstance(r, dict) and r.get("updated_at") and
        datetime.fromisoformat(r["updated_at"].replace("Z", "+00:00")) > cutoff
        for r in repos
    )

    return GitHubData(
        username=username,
        profile_url=f"https://github.com/{username}",
        public_repos=user_data.get("public_repos", 0),
        followers=user_data.get("followers", 0),
        total_stars=total_stars,
        total_forks=total_forks,
        top_languages=top_languages,
        recent_activity=recent_activity,
    )


def calculate_github_score(github_data: Optional[GitHubData]) -> float:
    """
    Compute a numeric GitHub score based on profile stats.
    Max practical value is ~30 points.
    """
    if not github_data:
        return 0.0

    score = 0.0
    score += min(github_data.public_repos * 0.5, 15.0)   # up to 15 pts
    score += min(github_data.total_stars * 0.3, 10.0)    # up to 10 pts
    score += min(github_data.followers * 0.1, 3.0)       # up to 3 pts
    score += 2.0 if github_data.recent_activity else 0.0  # activity bonus
    return round(score, 2)
