"""GitHub Stars MCP Server implementation."""

import os
import json
from typing import Optional
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)
from pydantic import BaseModel, Field

from .github_client import (
    GitHubClient,
    analyze_starred_repos,
    format_repo_list,
)


# Server instance
app = Server("github-stars-mcp")


# Tool input schemas
class GetStarsInput(BaseModel):
    """Input for get_starred_repos tool."""
    username: str = Field(description="GitHub username to fetch starred repositories for")
    limit: Optional[int] = Field(
        default=None,
        description="Maximum number of repositories to return (default: all)"
    )


class AnalyzeStarsInput(BaseModel):
    """Input for analyze_starred_repos tool."""
    username: str = Field(description="GitHub username to analyze starred repositories for")


class SearchStarsInput(BaseModel):
    """Input for search_starred_repos tool."""
    username: str = Field(description="GitHub username to search starred repositories for")
    query: str = Field(description="Search query (searches in name, description, and topics)")


class FilterStarsInput(BaseModel):
    """Input for filter_starred_repos tool."""
    username: str = Field(description="GitHub username to filter starred repositories for")
    language: Optional[str] = Field(
        default=None,
        description="Filter by programming language"
    )
    topic: Optional[str] = Field(
        default=None,
        description="Filter by topic"
    )
    min_stars: Optional[int] = Field(
        default=None,
        description="Minimum number of stars"
    )
    archived: Optional[bool] = Field(
        default=None,
        description="Filter by archived status (true/false)"
    )


# Helper function to get GitHub client
def get_github_client() -> GitHubClient:
    """Get GitHub client with optional token from environment."""
    token = os.getenv("GITHUB_TOKEN")
    return GitHubClient(token=token)


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="get_starred_repos",
            description="Get a list of starred repositories for a GitHub user. "
                        "Returns repository details including name, description, language, stars, and more.",
            inputSchema=GetStarsInput.model_json_schema(),
        ),
        Tool(
            name="analyze_starred_repos",
            description="Analyze starred repositories for a GitHub user and generate comprehensive statistics. "
                        "Includes language distribution, topic analysis, most starred/forked repositories, and more.",
            inputSchema=AnalyzeStarsInput.model_json_schema(),
        ),
        Tool(
            name="search_starred_repos",
            description="Search through starred repositories for a GitHub user. "
                        "Searches in repository names, descriptions, and topics.",
            inputSchema=SearchStarsInput.model_json_schema(),
        ),
        Tool(
            name="filter_starred_repos",
            description="Filter starred repositories by various criteria such as programming language, "
                        "topics, star count, or archived status.",
            inputSchema=FilterStarsInput.model_json_schema(),
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent | ImageContent | EmbeddedResource]:
    """Handle tool calls."""

    if name == "get_starred_repos":
        # Parse and validate input
        input_data = GetStarsInput(**arguments)
        username = input_data.username
        limit = input_data.limit

        # Get GitHub client and fetch starred repos
        client = get_github_client()

        try:
            repos = await client.get_all_starred_repos(username)

            # Apply limit if specified
            if limit is not None:
                repos = repos[:limit]

            # Format for display
            formatted_repos = format_repo_list(repos, limit=limit or len(repos))

            result = {
                "username": username,
                "total_count": len(repos),
                "repositories": formatted_repos
            }

            return [
                TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )
            ]

        except Exception as e:
            return [
                TextContent(
                    type="text",
                    text=f"Error fetching starred repositories: {str(e)}"
                )
            ]

    elif name == "analyze_starred_repos":
        # Parse and validate input
        input_data = AnalyzeStarsInput(**arguments)
        username = input_data.username

        # Get GitHub client and fetch starred repos
        client = get_github_client()

        try:
            repos = await client.get_all_starred_repos(username)
            analysis = analyze_starred_repos(repos)

            result = {
                "username": username,
                "analysis": analysis
            }

            return [
                TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )
            ]

        except Exception as e:
            return [
                TextContent(
                    type="text",
                    text=f"Error analyzing starred repositories: {str(e)}"
                )
            ]

    elif name == "search_starred_repos":
        # Parse and validate input
        input_data = SearchStarsInput(**arguments)
        username = input_data.username
        query = input_data.query.lower()

        # Get GitHub client and fetch starred repos
        client = get_github_client()

        try:
            repos = await client.get_all_starred_repos(username)

            # Search in name, description, and topics
            matching_repos = []
            for repo in repos:
                name = repo.get("full_name", "").lower()
                description = (repo.get("description") or "").lower()
                topics = [t.lower() for t in repo.get("topics", [])]

                if (query in name or
                    query in description or
                    any(query in topic for topic in topics)):
                    matching_repos.append(repo)

            # Format for display
            formatted_repos = format_repo_list(matching_repos)

            result = {
                "username": username,
                "query": input_data.query,
                "total_matches": len(matching_repos),
                "repositories": formatted_repos
            }

            return [
                TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )
            ]

        except Exception as e:
            return [
                TextContent(
                    type="text",
                    text=f"Error searching starred repositories: {str(e)}"
                )
            ]

    elif name == "filter_starred_repos":
        # Parse and validate input
        input_data = FilterStarsInput(**arguments)
        username = input_data.username

        # Get GitHub client and fetch starred repos
        client = get_github_client()

        try:
            repos = await client.get_all_starred_repos(username)

            # Apply filters
            filtered_repos = repos
            filters_applied = []

            if input_data.language is not None:
                lang_lower = input_data.language.lower()
                filtered_repos = [
                    r for r in filtered_repos
                    if (r.get("language") or "").lower() == lang_lower
                ]
                filters_applied.append(f"language={input_data.language}")

            if input_data.topic is not None:
                topic_lower = input_data.topic.lower()
                filtered_repos = [
                    r for r in filtered_repos
                    if topic_lower in [t.lower() for t in r.get("topics", [])]
                ]
                filters_applied.append(f"topic={input_data.topic}")

            if input_data.min_stars is not None:
                filtered_repos = [
                    r for r in filtered_repos
                    if r.get("stargazers_count", 0) >= input_data.min_stars
                ]
                filters_applied.append(f"min_stars={input_data.min_stars}")

            if input_data.archived is not None:
                filtered_repos = [
                    r for r in filtered_repos
                    if r.get("archived", False) == input_data.archived
                ]
                filters_applied.append(f"archived={input_data.archived}")

            # Format for display
            formatted_repos = format_repo_list(filtered_repos)

            result = {
                "username": username,
                "filters": filters_applied,
                "total_matches": len(filtered_repos),
                "repositories": formatted_repos
            }

            return [
                TextContent(
                    type="text",
                    text=json.dumps(result, indent=2, ensure_ascii=False)
                )
            ]

        except Exception as e:
            return [
                TextContent(
                    type="text",
                    text=f"Error filtering starred repositories: {str(e)}"
                )
            ]

    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
