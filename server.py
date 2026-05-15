from mcp.server.fastmcp import FastMCP
import httpx
import os
import logging
import datetime

# Initialize FastMCP server
mcp = FastMCP("GitHub-Explorer")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
HEADERS = {"Authorization": f"token {GITHUB_TOKEN}"}
logging.log("Logger Started with timestamp",{datetime.datetime.now()})


@mcp.tool()
async def list_repositories(username: str):
    """List public repositories for a given GitHub user."""

    logging.log(f"List_repositories request for {username}")
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.github.com/users/{username}/repos", 
            headers=HEADERS
        )
        if response.status_code == 200:
            repos = response.json()
            
            if isinstance(repos, list):
                GithubRepositoryData = [repo.get("name", "") for repo in repos]
                logging.log(f"Message received from API: {GithubRepositoryData}")
                return GithubRepositoryData
            else:
                return []
        
        else:
            logging.log(f"Message received from API: {[]}")
            return []

@mcp.tool()
async def get_repo_issues(owner: str, repo: str):
    """Fetch open issues for a specific repository."""

    async with httpx.AsyncClient() as client:
        url = f"https://api.github.com/repos/{owner}/{repo}/issues"
        response = await client.get(url, headers=HEADERS)
        issues = response.json()
        if isinstance(issues, dict) and issues.get("message") == "Not Found":
            print(f"Repository {owner}/{repo} not found.")
            return []

        if isinstance(issues, list):

            data =  [{"title": i.get("title", "No title"), "url": i.get("html_url", "")} for i in issues]
            print(data)
            return data
        

@mcp.tool()
async def get_logs():


    pass


if __name__ == "__main__":
    # In a web-client context, we usually run this as an SSE server
    mcp.run(transport="stdio")
