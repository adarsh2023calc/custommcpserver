from mcp.server.fastmcp import FastMCP
import httpx
import os
import logging
import datetime
from pathlib import Path

# Initialize FastMCP server
mcp = FastMCP("GitHub-Explorer")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
HEADERS = {"Authorization": f"token {GITHUB_TOKEN}"}

logging.basicConfig(
    filename='logs/server.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
logger.info(f"Logger Started with timestamp: {datetime.datetime.now()}")


@mcp.tool()
async def list_repositories(username: str):
    """List public repositories for a given GitHub user."""

    logger.info(f"List_repositories request for {username}")
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.github.com/users/{username}/repos", 
            headers=HEADERS
        )
        if response.status_code == 200:
            repos = response.json()
            
            if isinstance(repos, list):
                GithubRepositoryData = [repo.get("name", "") for repo in repos]
                logger.info(f"Message received from API: {GithubRepositoryData}")
                return GithubRepositoryData
            else:
                return []
        
        else:
            logger.info(f"Message received from API: {[]}")
            return []

@mcp.tool()
async def get_repo_issues(owner: str, repo: str):
    """Fetch open issues for a specific repository."""

    async with httpx.AsyncClient() as client:
        url = f"https://api.github.com/repos/{owner}/{repo}/issues"
        response = await client.get(url, headers=HEADERS)
        issues = response.json()
        if isinstance(issues, dict) and issues.get("message") == "Not Found":
            logger.info(f"Repository {owner}/{repo} not found.")
            return []

        if isinstance(issues, list):

            data =  [{"title": i.get("title", "No title"), "url": i.get("html_url", "")} for i in issues]
            logger.info(f"Retrieved issues for {owner}/{repo}: {data}")
            return data
        

@mcp.tool()
async def get_logs():
    """Retrieve the last N lines of server logs."""
    log_file = Path('logs/server.log')
    print(f"Fetching logs from {log_file}")
    if not log_file.exists():
        return ["No logs available."]
    with open(log_file, 'r') as f:
        all_lines = f.readlines()
        return all_lines[-100:]  # Return the last 100 lines of logs

@mcp.tool()
async def get_github_logs(owner: str, repo: str, limit: int = 10):
    """Fetch recent commit logs for a GitHub repository."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"https://api.github.com/repos/{owner}/{repo}/commits?per_page={limit}",
            headers=HEADERS
        )
        if response.status_code == 200:
            commits = response.json()
            return [
                {
                    "sha": c["sha"][:7],
                    "message": c["commit"]["message"],
                    "author": c["commit"]["author"]["name"],
                    "date": c["commit"]["author"]["date"]
                } for c in commits
            ]
        return []


#async def create_issue(owner:str, repo:str):
    


if __name__ == "__main__":
    # In a web-client context, we usually run this as an SSE server
    mcp.run(transport="stdio")
