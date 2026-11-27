# Decisions

Each entry: the decision, the options, what we picked and why.

## 2026-11-27: Public repo, personal notes stay local
- **Options:** private repo with everything in it; public repo with everything; public repo with personal files kept out of git.
- **Picked:** public repo. Code, design decisions and status are public. Personal notes and working instructions are listed in `.gitignore` and stay on the local machine only.
- **Why:** the build and its decisions are worth sharing. Personal details are not. Git history is permanent, so private files must never be committed, not just deleted later.

## 2026-11-27: Dataset is Open Icecat
- **Options:** Open Icecat (brand-supplied electronics specs, free account, per-product XML) or Open Food Facts (crowd-entered food data, no account, one big download).
- **Picked:** Open Icecat.
- **Why:** answers come from manufacturers, so the golden set is a trustworthy answer key. Open Food Facts answers are often wrong or missing, which would blur whether a miss is the pipeline's fault. Cost: needs an account and per-product fetching.

## 2026-11-27: Use one Claude Code install (desktop app)
- **Options:** also install the terminal version (about 350 MB), or use only the desktop app.
- **Picked:** desktop app only.
- **Why:** it does the same job. Fewest moving parts.

## 2026-11-27: Commit email is the GitHub noreply address
- **Options:** personal email, or GitHub noreply.
- **Picked:** noreply.
- **Why:** the repo is public; noreply keeps the real email out of history while commits still link to the GitHub account.

## 2026-11-27: Install tools with Homebrew
- **Options:** each tool's own installer, or Homebrew.
- **Picked:** Homebrew (uv, Ollama).
- **Why:** one way to install, update and remove everything.
