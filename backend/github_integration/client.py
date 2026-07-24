import os
from github import Github

def post_comment_to_pr(repo_url: str, pr_number: int, comment_body: str) -> bool:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("GITHUB_TOKEN not set, skipping PR comment.")
        return False
        
    try:
        g = Github(token)
        # Parse repo name
        parts = repo_url.rstrip("/").split("/")
        repo_name = f"{parts[-2]}/{parts[-1].replace('.git', '')}"
        
        repo = g.get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        pr.create_issue_comment(comment_body)
        print(f"Comment posted to PR #{pr_number}")
        return True
    except Exception as e:
        print(f"Error posting comment to PR: {e}")
        return False
