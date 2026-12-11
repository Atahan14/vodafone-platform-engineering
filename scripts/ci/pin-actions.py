import pathlib
import re
import subprocess

for p in pathlib.Path(".github/workflows").glob("*.yml"):
    def pin(m):
        repo, tag = m.groups()
        sha = subprocess.check_output([
            "gh", "api", f"repos/{repo}/commits/{tag}",
            "--jq", ".sha"
        ], text=True).strip()
        if not re.fullmatch(r"[a-f0-9]{40}", sha):
            raise ValueError(f"Invalid SHA: {repo}@{tag}")
        print(f"{repo}@{tag} -> {sha}")
        return f"uses: {repo}@{sha} # {tag}"

    p.write_text(re.sub(
        r"uses: ([\w.-]+/[\w.-]+)@([\w.-]+)",
        pin, p.read_text()
    ))
