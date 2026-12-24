"""Read-only feasibility spike for the proposed Context Passport (not Code0).
Run: python context_passport_probe.py /path/to/local/repo --index-commit SHA --shared
For trusted local repos only: no intentional network requests or writes.
Git status is not a sandbox; this is not a security audit.
Only test fixture metadata is supplied by CLI. No Code0 internal API is used.
"""
import argparse, json, os, re, subprocess
from pathlib import Path

def git(repo, *args):
    env=dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
    result=subprocess.run(["git","-c","core.fsmonitor=false","-c","core.untrackedCache=false","-C",str(repo),*args], text=True,
                          capture_output=True, timeout=5, env=env, check=True)
    return result.stdout.strip()

def passport(repo, *, shared=False, index_commit=None, index_state="none"):
    repo=Path(repo).resolve()
    if index_commit and not re.fullmatch(r"[0-9A-Fa-f]{40}|[0-9A-Fa-f]{64}", index_commit):
        raise ValueError("Supply a full Git object ID, not a branch or shell expression")
    try:
        head=git(repo,"rev-parse","HEAD")
        branch=git(repo,"branch","--show-current") or "(detached HEAD)"
        dirty=bool(git(repo,"status","--porcelain=v1","--untracked-files=normal"))
    except (subprocess.SubprocessError,OSError):
        return {"local":"unavailable","graph":"unknown","readiness":"blocked",
                "reason":"Local Git state could not be verified"}
    data={"local":"available","head":head,"branch":branch,"dirty":dirty,
          "index_commit":index_commit if shared else None}
    if not shared:
        data.update(graph="not_shared",readiness="limited",reason="No shared index authorized")
    elif index_state != "ready":
        data.update(graph=index_state,readiness="limited",reason="Index not ready")
    elif not index_commit:
        data.update(graph="unknown",readiness="limited",reason="Index revision missing")
    elif index_commit.lower()!=head.lower() or dirty:
        data.update(graph="revision_mismatch",readiness="limited",reason="Graph may not describe working tree")
    else:
        data.update(graph="revision_match",readiness="scoped_ready",reason="Ref matches; coverage still not proven")
    return data

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("repo");p.add_argument("--shared",action="store_true")
    p.add_argument("--index-commit");p.add_argument("--index-state",choices=["none","queued","indexing","ready","failed","unknown"],default="none")
    a=p.parse_args();print(json.dumps(passport(a.repo,shared=a.shared,index_commit=a.index_commit,index_state=a.index_state),indent=2))
