"""GitHub API client for fetching starred repositories."""

import httpx
from typing import Optional, List, Dict, Any
from datetime import datetime


class GitHubClient:
    """Client for interacting with GitHub API."""

    BASE_URL = "https://api.github.com"

    def __init__(self, token: Optional[str] = None):
        """
        Initialize GitHub client.

        Args:
            token: Optional GitHub personal access token for authenticated requests
        """
        self.token = token
        self.headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"

    async def get_starred_repos(
        self,
        username: str,
        page: int = 1,
        per_page: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get starred repositories for a user.

        Args:
            username: GitHub username
            page: Page number for pagination
            per_page: Number of results per page (max 100)

        Returns:
            List of starred repository data
        """
        url = f"{self.BASE_URL}/users/{username}/starred"
        params = {
            "page": page,
            "per_page": min(per_page, 100)
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()

    async def get_all_starred_repos(self, username: str) -> List[Dict[str, Any]]:
        """
        Get all starred repositories for a user (handles pagination).

        Args:
            username: GitHub username

        Returns:
            List of all starred repository data
        """
        all_repos = []
        page = 1

        while True:
            repos = await self.get_starred_repos(username, page=page, per_page=100)
            if not repos:
                break
            all_repos.extend(repos)
            page += 1

            # Safety limit to prevent infinite loops
            if page > 100:  # max 10,000 stars
                break

        return all_repos

    async def get_user_info(self, username: str) -> Dict[str, Any]:
        """
        Get user profile information.

        Args:
            username: GitHub username

        Returns:
            User profile data
        """
        url = f"{self.BASE_URL}/users/{username}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()


def analyze_starred_repos(repos: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze starred repositories and generate statistics.

    Args:
        repos: List of repository data from GitHub API

    Returns:
        Dictionary containing analysis results
    """
    if not repos:
        return {
            "total_count": 0,
            "message": "No starred repositories found"
        }

    # Basic statistics
    total_count = len(repos)
    languages = {}
    topics = {}
    total_stars = 0
    total_forks = 0
    archived_count = 0
    has_wiki_count = 0
    has_issues_count = 0

    most_starred = None
    most_forked = None
    most_recent = None

    for repo in repos:
        # Language statistics
        lang = repo.get("language") or "Unknown"
        languages[lang] = languages.get(lang, 0) + 1

        # Topic statistics
        for topic in repo.get("topics", []):
            topics[topic] = topics.get(topic, 0) + 1

        # Stars and forks
        stars = repo.get("stargazers_count", 0)
        forks = repo.get("forks_count", 0)
        total_stars += stars
        total_forks += forks

        # Repository features
        if repo.get("archived"):
            archived_count += 1
        if repo.get("has_wiki"):
            has_wiki_count += 1
        if repo.get("has_issues"):
            has_issues_count += 1

        # Most starred repository
        if most_starred is None or stars > most_starred["stargazers_count"]:
            most_starred = repo

        # Most forked repository
        if most_forked is None or forks > most_forked["forks_count"]:
            most_forked = repo

        # Most recently starred
        if most_recent is None:
            most_recent = repo

    # Sort languages and topics by count
    top_languages = sorted(languages.items(), key=lambda x: x[1], reverse=True)[:10]
    top_topics = sorted(topics.items(), key=lambda x: x[1], reverse=True)[:20]

    return {
        "total_count": total_count,
        "statistics": {
            "total_stars": total_stars,
            "average_stars": total_stars / total_count if total_count > 0 else 0,
            "total_forks": total_forks,
            "average_forks": total_forks / total_count if total_count > 0 else 0,
            "archived_count": archived_count,
            "has_wiki_count": has_wiki_count,
            "has_issues_count": has_issues_count,
        },
        "languages": {
            "total_unique": len(languages),
            "top_languages": [{"language": lang, "count": count} for lang, count in top_languages]
        },
        "topics": {
            "total_unique": len(topics),
            "top_topics": [{"topic": topic, "count": count} for topic, count in top_topics]
        },
        "most_starred": {
            "name": most_starred["full_name"],
            "stars": most_starred["stargazers_count"],
            "description": most_starred.get("description", ""),
            "url": most_starred["html_url"]
        } if most_starred else None,
        "most_forked": {
            "name": most_forked["full_name"],
            "forks": most_forked["forks_count"],
            "description": most_forked.get("description", ""),
            "url": most_forked["html_url"]
        } if most_forked else None,
        "most_recent": {
            "name": most_recent["full_name"],
            "description": most_recent.get("description", ""),
            "url": most_recent["html_url"]
        } if most_recent else None
    }


def format_repo_list(repos: List[Dict[str, Any]], limit: int = 50) -> List[Dict[str, Any]]:
    """
    Format repository list for display.

    Args:
        repos: List of repository data
        limit: Maximum number of repositories to include

    Returns:
        Formatted list of repositories
    """
    formatted = []

    for repo in repos[:limit]:
        formatted.append({
            "full_name": repo["full_name"],
            "description": repo.get("description", "No description"),
            "language": repo.get("language", "Unknown"),
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0),
            "url": repo["html_url"],
            "topics": repo.get("topics", []),
            "archived": repo.get("archived", False),
            "updated_at": repo.get("updated_at", ""),
        })

    return formatted
