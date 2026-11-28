# Agent Answer 18

Opened one pull request per branch and squash merged them into `master` in dependency order: `docs/usage-log`, `docs/source-inventory`, `feat/data-extract`, `feat/pipeline-notebook`, then `chore/reference-data`. Each stacked pull request was retargeted to `master` after the previous one merged.

Removing `data.zip` from history needs a history rewrite and a force push to `master`; `git prune` alone does not remove committed files. That step changes every commit hash after the zip was added and cannot be undone on the remote, so it is a separate decision for the user.
