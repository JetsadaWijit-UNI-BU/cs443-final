---
name: Pull Requests
description: Pull request titles, merge approval and merge method
---

# Pull Requests

* One pull request per branch.
* Titles are plain, human readable text, never a Conventional Commit prefix.
* Assign the owner to every pull request.
* **Merge only when the owner explicitly approves.**
* Merge method: **squash merge**, with a Conventional Commit squash title.
* Stacked pull requests merge in dependency order. After a squash merge, merge `master` into the next branch to resolve conflicts; do not force push.
