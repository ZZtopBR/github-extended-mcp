# GitHub Extended MCP

[![tests](https://github.com/ZZtopBR/github-extended-mcp/actions/workflows/tests.yml/badge.svg)](https://github.com/ZZtopBR/github-extended-mcp/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

An MCP server that extends Claude's GitHub capabilities beyond the standard Docker-based server. Covers gists, starring, profile management, notifications, and other API operations.

## Why

The standard GitHub MCP server (`ghcr.io/github/github-mcp-server`) exposes 26 tools focused on repos, PRs, issues, and code search. This server fills the gaps: **gists**, **starring**, **profile updates**, and **notifications**.

Use both together for complete GitHub coverage from Claude.

## Tools (10)

| Tool | Description |
|------|-------------|
| `create_gist` | Create a public or secret gist |
| `list_gists` | List your gists with pagination |
| `get_gist` | Get a gist with full file contents |
| `delete_gist` | Delete a gist by ID |
| `star_repo` | Star a repository |
| `unstar_repo` | Unstar a repository |
| `list_starred` | List your starred repos |
| `get_profile` | Get your GitHub profile info |
| `update_profile` | Update name, bio, company, location, blog |
| `list_notifications` | List unread notifications |

## Quick Start

Nothing to clone. With [uv](https://docs.astral.sh/uv/) installed, Claude starts the server straight from GitHub (see the config below). To try it by hand:

```bash
uvx --from git+https://github.com/ZZtopBR/github-extended-mcp github-extended-mcp
```

Or install it with pip, which gives the same `github-extended-mcp` command:

```bash
pip install git+https://github.com/ZZtopBR/github-extended-mcp
```

## Token

Create a Personal Access Token at [github.com/settings/tokens](https://github.com/settings/tokens) with scopes: `gist`, `user`, `notifications`, `read:user`.

## Connect to Claude Desktop

```json
{
  "mcpServers": {
    "github-extended": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/ZZtopBR/github-extended-mcp", "github-extended-mcp"],
      "env": { "GITHUB_TOKEN": "ghp_your_token_here" }
    }
  }
}
```

**Claude Code:**

```bash
claude mcp add github-extended -e GITHUB_TOKEN=ghp_your_token_here -- uvx --from git+https://github.com/ZZtopBR/github-extended-mcp github-extended-mcp
```

Older setups that run `python /path/to/github-extended-mcp/src/server.py` keep working.

## Using alongside the standard GitHub MCP

Run both for full coverage:

```json
{
  "mcpServers": {
    "github": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "-e", "GITHUB_PERSONAL_ACCESS_TOKEN", "ghcr.io/github/github-mcp-server"],
      "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_token" }
    },
    "github-extended": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/ZZtopBR/github-extended-mcp", "github-extended-mcp"],
      "env": { "GITHUB_TOKEN": "ghp_token" }
    }
  }
}
```

## Usage

```
"Create a gist with my Python snippet"
"List my recent gists"
"Star the repo anthropics/courses"
"Update my GitHub bio"
"Show my unread notifications"
```

## Tests

The GitHub API is replaced by a fake, so the tests need no token and no network. They check the request sent, the error handling and that all 10 tools register:

```bash
pip install .
python -m unittest discover -s tests -v
```

They run on every push in GitHub Actions (Python 3.10 and 3.12).

## License

MIT

---

*Built with [FastMCP](https://github.com/jlowin/fastmcp) and the [GitHub REST API](https://docs.github.com/en/rest).*
