import os, subprocess
from google import genai
from github import Github

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
MODEL = os.getenv("MODEL", "gemini-2.5-flash")

def get_diff():
    base = os.environ.get("BASE", "origin/main")
    return subprocess.run(["git", "diff", f"{base}...HEAD"],
                          capture_output=True, text=True).stdout

def scan():
    r = subprocess.run(["bandit", "-r", ".", "-q"],
                       capture_output=True, text=True)
    return r.stdout[:5000]

def review(diff, scan_out):
    prompt = ("You are a code reviewer. Flag bugs, security issues and "
              "bad practices in this pull request. Be concise, use bullets.\n\n"
              f"DIFF:\n{diff[:20000]}\n\nSCAN RESULTS:\n{scan_out}")
    return client.models.generate_content(model=MODEL, contents=prompt).text

if __name__ == "__main__":
    text = review(get_diff(), scan())
    gh = Github(os.environ["GITHUB_TOKEN"])
    repo = gh.get_repo(os.environ["GITHUB_REPOSITORY"])
    repo.get_pull(int(os.environ["PR_NUMBER"])).create_issue_comment(text)
