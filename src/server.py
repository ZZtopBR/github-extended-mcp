"""Kept so old configs that run `python src/server.py` keep working."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from github_extended_mcp.server import main  # noqa: E402

if __name__ == "__main__":
    main()