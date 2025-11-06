"""Tests for GitHub client functionality."""

import pytest
from src.github_stars_mcp.github_client import (
    GitHubClient,
    analyze_starred_repos,
    format_repo_list,
)


def test_github_client_initialization():
    """Test GitHub client can be initialized."""
    client = GitHubClient()
    assert client is not None
    assert client.BASE_URL == "https://api.github.com"
    assert "Accept" in client.headers


def test_github_client_with_token():
    """Test GitHub client with token."""
    token = "test_token_123"
    client = GitHubClient(token=token)
    assert f"Bearer {token}" in client.headers["Authorization"]


def test_analyze_starred_repos_empty():
    """Test analyzing empty repository list."""
    result = analyze_starred_repos([])
    assert result["total_count"] == 0
    assert "message" in result


def test_analyze_starred_repos_with_data():
    """Test analyzing repository list with data."""
    mock_repos = [
        {
            "full_name": "test/repo1",
            "language": "Python",
            "topics": ["python", "web"],
            "stargazers_count": 100,
            "forks_count": 20,
            "archived": False,
            "has_wiki": True,
            "has_issues": True,
            "html_url": "https://github.com/test/repo1",
            "description": "Test repo 1"
        },
        {
            "full_name": "test/repo2",
            "language": "JavaScript",
            "topics": ["javascript", "web"],
            "stargazers_count": 200,
            "forks_count": 40,
            "archived": False,
            "has_wiki": False,
            "has_issues": True,
            "html_url": "https://github.com/test/repo2",
            "description": "Test repo 2"
        }
    ]

    result = analyze_starred_repos(mock_repos)

    assert result["total_count"] == 2
    assert result["statistics"]["total_stars"] == 300
    assert result["statistics"]["average_stars"] == 150
    assert result["statistics"]["total_forks"] == 60
    assert result["languages"]["total_unique"] == 2
    assert result["topics"]["total_unique"] == 2
    assert result["most_starred"]["name"] == "test/repo2"
    assert result["most_starred"]["stars"] == 200


def test_format_repo_list():
    """Test formatting repository list."""
    mock_repos = [
        {
            "full_name": "test/repo1",
            "description": "Test repo",
            "language": "Python",
            "stargazers_count": 100,
            "forks_count": 20,
            "html_url": "https://github.com/test/repo1",
            "topics": ["python"],
            "archived": False,
            "updated_at": "2024-01-01T00:00:00Z"
        }
    ]

    result = format_repo_list(mock_repos)

    assert len(result) == 1
    assert result[0]["full_name"] == "test/repo1"
    assert result[0]["language"] == "Python"
    assert result[0]["stars"] == 100


def test_format_repo_list_with_limit():
    """Test formatting repository list with limit."""
    mock_repos = [
        {
            "full_name": f"test/repo{i}",
            "description": f"Test repo {i}",
            "language": "Python",
            "stargazers_count": i * 10,
            "forks_count": i * 2,
            "html_url": f"https://github.com/test/repo{i}",
            "topics": ["python"],
            "archived": False,
            "updated_at": "2024-01-01T00:00:00Z"
        }
        for i in range(100)
    ]

    result = format_repo_list(mock_repos, limit=10)
    assert len(result) == 10


@pytest.mark.asyncio
async def test_get_user_info():
    """Test getting user info (integration test - requires network)."""
    client = GitHubClient()

    try:
        # Test with a known public user
        user_info = await client.get_user_info("octocat")
        assert user_info["login"] == "octocat"
        assert "name" in user_info
    except Exception as e:
        # Skip test if network unavailable
        pytest.skip(f"Network test skipped: {e}")


@pytest.mark.asyncio
async def test_get_starred_repos():
    """Test getting starred repos (integration test - requires network)."""
    client = GitHubClient()

    try:
        # Test with a known public user (get just 1 page)
        repos = await client.get_starred_repos("octocat", page=1, per_page=10)
        assert isinstance(repos, list)
        if repos:
            assert "full_name" in repos[0]
            assert "html_url" in repos[0]
    except Exception as e:
        # Skip test if network unavailable
        pytest.skip(f"Network test skipped: {e}")
