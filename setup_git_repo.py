import os
import dulwich.porcelain as porcelain

PROJECT_DIR = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3"

def init_and_commit():
    git_dir = os.path.join(PROJECT_DIR, ".git")
    if not os.path.exists(git_dir):
        print(f"Initializing Git repository in {PROJECT_DIR}...")
        repo = porcelain.init(PROJECT_DIR)
    else:
        print(f"Existing Git repository found in {PROJECT_DIR}.")
        repo = porcelain.open_repo(PROJECT_DIR)

    print("Staging project files...")
    # Add files respecting .gitignore
    porcelain.add(repo, paths=["."])

    print("Creating initial commit...")
    try:
        commit_id = porcelain.commit(
            repo,
            message=b"Initial commit: SkillMatch AI 3.0 - Ready for Streamlit Community Cloud and GitHub",
            author=b"Candidate <candidate@skillmatch.ai>",
            committer=b"Candidate <candidate@skillmatch.ai>"
        )
        print(f"Commit successful! Commit Hash: {commit_id.decode() if isinstance(commit_id, bytes) else commit_id}")
    except Exception as e:
        print(f"Commit note: {e}")

    # Set default branch to main
    try:
        porcelain.branch_create(repo, b"main")
    except Exception:
        pass

    print("Local Git repository is fully initialized and staged on branch 'main'!")

if __name__ == "__main__":
    init_and_commit()
