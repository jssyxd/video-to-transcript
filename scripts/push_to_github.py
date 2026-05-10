#!/usr/bin/env python3
"""
Script to create a GitHub repository and push code to it.

Usage:
    python scripts/push_to_github.py --check
    python scripts/push_to_github.py --create
    python scripts/push_to_github.py --push
    python scripts/push_to_github.py --all
"""

import argparse
import os
import subprocess
import sys
import requests
from pathlib import Path


class GitHubRepoCreator:
    """Handles GitHub repository creation and code push operations."""

    def __init__(self, username: str, token: str, repo_name: str):
        self.username = username
        self.token = token
        self.repo_name = repo_name
        self.api_base = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }

    def check_repo_exists(self) -> bool:
        """Check if the repository already exists on GitHub."""
        url = f"{self.api_base}/repos/{self.username}/{self.repo_name}"
        response = requests.get(url, headers=self.headers, timeout=30)
        return response.status_code == 200

    def create_repo(self, description: str = "", private: bool = False) -> bool:
        """
        Create a new GitHub repository.

        Args:
            description: Repository description
            private: Whether the repo should be private

        Returns:
            True if created successfully, False otherwise
        """
        if self.check_repo_exists():
            print(f"Repository '{self.repo_name}' already exists.")
            return True

        url = f"{self.api_base}/user/repos"
        data = {
            "name": self.repo_name,
            "description": description,
            "private": private,
            "auto_init": False,
            "gitignore_template": "Python"
        }

        response = requests.post(url, headers=self.headers, json=data, timeout=30)

        if response.status_code == 201:
            print(f"Successfully created repository '{self.repo_name}'.")
            return True
        else:
            print(f"Failed to create repository: {response.status_code}")
            try:
                print(response.json())
            except ValueError:
                print(response.text)
            return False

    def init_and_push(self, remote_url: str = None) -> bool:
        """
        Initialize git repo if needed and push all files to GitHub.

        Args:
            remote_url: Optional remote URL. If not provided, constructs from token.

        Returns:
            True if successful, False otherwise
        """
        project_root = Path(__file__).parent.parent

        # Check if git is initialized
        git_dir = project_root / ".git"
        if not git_dir.exists():
            print("Initializing git repository...")
            subprocess.run(["git", "init"], cwd=project_root, check=True)
        else:
            print("Git repository already initialized.")

        # Set up remote
        # SECURITY NOTE: Token is embedded in URL for git operations.
        # This is a trade-off: git requires authentication but doesn't support
        # Bearer tokens natively. Consider using HTTPS + token in production.
        if remote_url is None:
            remote_url = f"https://{self.token}@github.com/{self.username}/{self.repo_name}.git"

        # Check if remote exists
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=project_root,
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print(f"Remote 'origin' already exists: {result.stdout.strip()}")
            # Update the remote URL to include token
            subprocess.run(
                ["git", "remote", "set-url", "origin", remote_url],
                cwd=project_root,
                check=True
            )
        else:
            subprocess.run(
                ["git", "remote", "add", "origin", remote_url],
                cwd=project_root,
                check=True
            )

        # Configure git user if not set
        try:
            subprocess.run(
                ["git", "config", "user.email"],
                cwd=project_root,
                capture_output=True,
                check=True
            )
        except subprocess.CalledProcessError:
            subprocess.run(
                ["git", "config", "user.email", "action@github.com"],
                cwd=project_root,
                check=True
            )

        try:
            subprocess.run(
                ["git", "config", "user.name"],
                cwd=project_root,
                capture_output=True,
                check=True
            )
        except subprocess.CalledProcessError:
            subprocess.run(
                ["git", "config", "user.name", self.username],
                cwd=project_root,
                check=True
            )

        # Add all files
        print("Adding all files...")
        subprocess.run(["git", "add", "."], cwd=project_root, check=True)

        # Check if there are files to commit
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=project_root,
            capture_output=True,
            text=True
        )

        if not result.stdout.strip():
            print("No changes to commit.")
        else:
            # Commit
            print("Committing files...")
            subprocess.run(
                ["git", "commit", "-m", "Initial commit"],
                cwd=project_root,
                check=True
            )

        # Push
        print(f"Pushing to '{self.repo_name}'...")
        result = subprocess.run(
            ["git", "push", "-u", "origin", "HEAD"],
            cwd=project_root,
        )

        if result.returncode != 0:
            print("Push failed.")
            return False

        print("Successfully pushed to GitHub!")
        return True


def main():
    parser = argparse.ArgumentParser(
        description="Create GitHub repository and push code"
    )
    parser.add_argument(
        "--username", "-u",
        default=os.environ.get("GITHUB_USERNAME", "jssyxd"),
        help="GitHub username"
    )
    parser.add_argument(
        "--token", "-t",
        default=os.environ.get("GITHUB_TOKEN"),
        help="GitHub token"
    )
    parser.add_argument(
        "--repo", "-r",
        default=os.environ.get("GITHUB_REPO", "video-to-transcript"),
        help="Repository name"
    )
    parser.add_argument(
        "--check", "-c",
        action="store_true",
        help="Check if repository exists"
    )
    parser.add_argument(
        "--create",
        action="store_true",
        help="Create the repository"
    )
    parser.add_argument(
        "--push",
        action="store_true",
        help="Push code to repository"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Check, create, and push all in one go"
    )
    parser.add_argument(
        "--description", "-d",
        default="Video to transcript conversion tool",
        help="Repository description"
    )
    parser.add_argument(
        "--private",
        action="store_true",
        help="Create private repository"
    )

    args = parser.parse_args()

    # Validate token
    token = args.token
    if not token:
        print("Error: GitHub token is required. Set GITHUB_TOKEN env var or use --token")
        sys.exit(1)

    creator = GitHubRepoCreator(args.username, token, args.repo)

    if args.check or args.all:
        if creator.check_repo_exists():
            print(f"Repository '{args.repo}' exists.")
        else:
            print(f"Repository '{args.repo}' does not exist.")

    if args.create or args.all:
        if not creator.create_repo(args.description, args.private):
            sys.exit(1)

    if args.push or args.all:
        if not creator.init_and_push():
            sys.exit(1)

    # If no action specified, show help
    if not any([args.check, args.create, args.push, args.all]):
        parser.print_help()


if __name__ == "__main__":
    main()
