import subprocess

REPO_URL = "https://github.com/YOUR_USERNAME/ab-testing-marketing-analysis.git"

def run(cmd):
    print(">", cmd)
    r = subprocess.run(cmd, shell=True, text=True, capture_output=True)
    print(r.stdout or r.stderr)
    return r.returncode

run("git init")
run("git add .")
run('git commit -m "Add A/B testing marketing campaign analysis"')
run("git branch -M main")
run("git remote remove origin")
run(f"git remote add origin {REPO_URL}")
run("git push -u origin main")
