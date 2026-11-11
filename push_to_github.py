import os
import sys
import dulwich.porcelain as porcelain

PROJECT_DIR = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3"

def push_repo(repo_url=None, token=None):
    repo = porcelain.open_repo(PROJECT_DIR)
    
    if not repo_url:
        if len(sys.argv) > 1:
            repo_url = sys.argv[1]
        else:
            print("\n" + "="*60)
            print("🚀 PUSH SKILLMATCH AI TO GITHUB")
            print("="*60)
            repo_url = input("Enter your GitHub repository URL (e.g. https://github.com/username/skillmatch-ai.git): ").strip()
    
    if not repo_url:
        print("Error: No repository URL provided.")
        return False

    # Normalize url format
    if not repo_url.endswith(".git"):
        repo_url += ".git"

    # If token is provided or passed in env
    github_token = token or os.environ.get("GITHUB_TOKEN")
    if not github_token and "@" not in repo_url:
        print("\nIf your repo requires authentication, enter your GitHub Personal Access Token (PAT):")
        print("(You can generate one at https://github.com/settings/tokens with 'repo' scope)")
        github_token = input("GitHub Token (leave blank if already authenticated or public): ").strip()

    target_url = repo_url
    if github_token and "@" not in repo_url:
        # Inject token into HTTPS URL: https://<token>@github.com/username/repo.git
        if repo_url.startswith("https://"):
            target_url = f"https://{github_token}@{repo_url[8:]}"
        elif repo_url.startswith("http://"):
            target_url = f"http://{github_token}@{repo_url[7:]}"

    print(f"\nPushing 'main' branch to: {repo_url}...")
    try:
        porcelain.push(
            repo,
            target_url,
            refspecs=["refs/heads/main:refs/heads/main"]
        )
        print("\n" + "="*60)
        print("✅ SUCCESS: Repository pushed to GitHub!")
        print("You can now connect this repo to https://share.streamlit.io")
        print("="*60 + "\n")
        return True
    except Exception as e:
        print(f"\n❌ Push failed: {e}")
        print("\nAlternative standard git push command:")
        print(f"git remote add origin {repo_url}")
        print("git branch -M main")
        print("git push -u origin main")
        return False

if __name__ == "__main__":
    push_repo()
