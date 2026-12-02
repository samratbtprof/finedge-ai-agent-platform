# FinEdge — Repository Publishing Guide

**Version:** 1.0
**Date:** 2 December 2026
**Scope:** Safe publication of the Python FinEdge repository documentation and code. The .NET repository is managed separately.

## 1. Current known Python Git state

The following was shared during project recovery:

- Local project: `D:\SAM_WORK\SAM_WS_Win\ai\FinEdge.AI`
- Branch: `master`
- Initial commit: `336823d` — `Initialise FinEdge AI project`
- No remote was shown by the earlier `git remote -v` output.
- `.env` and `.venv/` were shown ignored.
- Do not assume the current status is unchanged; re-run checks before committing or pushing.

## 2. Pre-publication safety checks

Open PowerShell/CMD in the Python repository:

```powershell
cd D:\SAM_WORK\SAM_WS_Win\ai\FinEdge.AI

git status --short
git branch --show-current
git remote -v
git log --oneline --decorate -10
git ls-files
git ls-files .env
git log --all --oneline -- .env
git check-ignore -v .env .venv
```

Confirm:

- `.env` is not tracked now and has not been committed in prior history.
- `.venv/`, Python caches, and test caches are ignored.
- No API keys, access tokens, private customer data, or local secrets are present in tracked files or commit history.
- Documentation describes actual status accurately.
- No unintended files are staged.

If a secret was ever committed, rotate it and remove it from repository history before making the repository public. Merely adding `.env` to `.gitignore` does not remove a secret from past commits.

## 3. Stage documentation only

After copying and reviewing the reconciled `README.md` and `docs/` directory, stage only those paths:

```powershell
git add README.md docs/
git diff --cached --name-only
git diff --cached --stat
```

Inspect the staged names. Do not stage `app/`, `data/`, or other implementation files in a documentation-only commit unless intentionally included and reviewed.

Commit:

```powershell
git commit -m "docs: reconcile FinEdge project baseline"
```

Verify:

```powershell
git status --short
git log -2 --oneline
```

## 4. Configure a GitHub remote

Create the GitHub repository under the intended owner and choose public/private visibility deliberately. Only after the secret/history checks pass should a public repository be used.

If the repository does not yet exist, create it through GitHub or the authenticated GitHub CLI. Then add the actual remote URL (do not copy an example URL blindly):

```powershell
git remote add origin <actual-repository-url>
git remote -v
```

If a remote already exists, inspect it before changing it. Do not overwrite a remote without understanding what it points to.

## 5. Branch naming and push

The initial repository was on `master`. Decide whether to keep `master` or rename to `main` consistently with the GitHub repository configuration. If retaining `master`:

```powershell
git push -u origin master
```

If intentionally renaming to `main` first:

```powershell
git branch -M main
git push -u origin main
```

Do not run both alternatives. Confirm the chosen default branch in GitHub after pushing.

## 6. Post-push verification

```powershell
git status --short
git remote -v
git log -1 --oneline
```

Open the repository page and confirm README rendering and document links. Record the repository URL and default branch in the project README and development journal.

## 7. Separate .NET repository

The ASP.NET Core service has its own repository and publishing lifecycle. Record its local path, remote URL, branch, ignore rules, and secret checks separately when the .NET implementation begins. Do not combine the Python and .NET Git histories.
