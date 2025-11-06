#!/usr/bin/env python3
"""Basic test script for GitHub Stars MCP server."""

import asyncio
import sys
from src.github_stars_mcp.github_client import GitHubClient, analyze_starred_repos


async def test_basic_functionality():
    """Test basic GitHub API functionality."""
    print("Testing GitHub Stars MCP Server...")
    print("-" * 50)

    # Initialize client
    client = GitHubClient()
    print("✓ GitHub client initialized")

    # Test with a well-known public user with few stars
    test_username = "mojombo"  # GitHub co-founder, has manageable number of stars

    try:
        # Test getting user info
        print(f"\nTesting user info for '{test_username}'...")
        user_info = await client.get_user_info(test_username)
        print(f"✓ User found: {user_info.get('name', 'N/A')} (@{user_info['login']})")

        # Test getting starred repos (just first page)
        print(f"\nTesting starred repos (first page)...")
        repos = await client.get_starred_repos(test_username, page=1, per_page=10)
        print(f"✓ Retrieved {len(repos)} repositories")

        if repos:
            print(f"\nFirst repository:")
            first_repo = repos[0]
            print(f"  - Name: {first_repo['full_name']}")
            print(f"  - Language: {first_repo.get('language', 'Unknown')}")
            print(f"  - Stars: {first_repo.get('stargazers_count', 0)}")

            # Test analysis
            print(f"\nTesting analysis...")
            analysis = analyze_starred_repos(repos)
            print(f"✓ Analysis completed:")
            print(f"  - Total repos: {analysis['total_count']}")
            print(f"  - Unique languages: {analysis['languages']['total_unique']}")
            print(f"  - Unique topics: {analysis['topics']['total_unique']}")

            if analysis['languages']['top_languages']:
                print(f"  - Top language: {analysis['languages']['top_languages'][0]['language']}")

        print("\n" + "-" * 50)
        print("✓ All basic tests passed!")
        return True

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run tests."""
    success = asyncio.run(test_basic_functionality())
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
