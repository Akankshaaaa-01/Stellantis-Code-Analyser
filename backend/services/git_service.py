import os
import shutil
import tempfile
import git
import requests

def get_work_dir(analysis_id: str) -> str:
    base = os.environ.get("IGNITE_WORK_DIR", tempfile.gettempdir())
    return os.path.join(base, f"ignite_{analysis_id}")

def _parse_repo_name(repo_url: str) -> str:
    parts = repo_url.rstrip("/").split("/")
    if len(parts) < 2:
        raise Exception("Invalid repository URL")
    return f"{parts[-2]}/{parts[-1].replace('.git', '')}"

def _github_headers() -> dict:
    headers = {"Accept": "application/vnd.github.v3+json"}
    github_token = os.environ.get("GITHUB_TOKEN")
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    return headers

def _save_diff(base_dir: str, diff: str):
    with open(os.path.join(base_dir, "change.diff"), "w", encoding="utf-8") as f:
        f.write(diff)

def read_diff(repo_path: str) -> str:
    path = os.path.join(os.path.dirname(repo_path), "change.diff")
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()

def clone_and_get_changes(repo_url: str, pr_number: int, analysis_id: str):
    base_dir = get_work_dir(analysis_id)
    if os.path.exists(base_dir):
        shutil.rmtree(base_dir, ignore_errors=True)
    os.makedirs(base_dir)
    
    repo_name = _parse_repo_name(repo_url)
    
    repo_path = os.path.join(base_dir, "repo")
    print(f"Cloning {repo_url} into {repo_path}...")
    git.Repo.clone_from(repo_url, repo_path, depth=1)
    
    api_url = f"https://api.github.com/repos/{repo_name}/pulls/{pr_number}/files"
    response = requests.get(api_url, headers=_github_headers(), timeout=30)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch PR files: {response.text}")
        
    files_data = response.json()
    changed_files = [f["filename"] for f in files_data if f["status"] != "removed"]
    
    _save_diff(base_dir, "\n".join(
        f"--- {f['filename']}\n{f.get('patch', '')}" for f in files_data))

    print(f"Detected changed files: {changed_files}")
    return repo_path, changed_files

def clone_and_get_latest_changes(repo_url: str, analysis_id: str):
    """Clone repo and return files changed in the latest commit."""
    base_dir = get_work_dir(analysis_id)
    if os.path.exists(base_dir):
        shutil.rmtree(base_dir, ignore_errors=True)
    os.makedirs(base_dir)

    repo_path = os.path.join(base_dir, "repo")
    print(f"Cloning {repo_url} (depth=2) into {repo_path}...")
    git.Repo.clone_from(repo_url, repo_path, depth=2)

    repo = git.Repo(repo_path)
    if len(list(repo.iter_commits(max_count=2))) < 2:
        changed_files = [
            f.replace("\\", "/")
            for f in repo.git.ls_files().splitlines()
            if f.endswith(".py")
        ][:20]
    else:
        diff_output = repo.git.diff("HEAD~1", "HEAD", "--name-only")
        changed_files = [
            f.strip().replace("\\", "/")
            for f in diff_output.splitlines()
            if f.strip() and not f.strip().endswith("/")
        ]
        _save_diff(base_dir, repo.git.diff("HEAD~1", "HEAD"))

    print(f"Detected changed files (latest commit): {changed_files}")
    return repo_path, changed_files

def clone_local_sample(analysis_id: str, sample_path: str):
    """Copy bundled sample repo for instant offline demo."""
    base_dir = get_work_dir(analysis_id)
    if os.path.exists(base_dir):
        shutil.rmtree(base_dir, ignore_errors=True)
    os.makedirs(base_dir)

    repo_path = os.path.join(base_dir, "repo")
    shutil.copytree(sample_path, repo_path)

    changed_files = ["services/payment.py"]
    return repo_path, changed_files

def cleanup_work_dir(analysis_id: str):
    base_dir = get_work_dir(analysis_id)
    if os.path.exists(base_dir):
        shutil.rmtree(base_dir, ignore_errors=True)
