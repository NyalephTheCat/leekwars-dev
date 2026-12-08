# AI sync through git

The Leek Wars editor has a **git client** per AI folder (`git/init`, `git/clone`,
`git/remote-add`, `git/fetch`, `git/pull`, `git/push`, `git/commit`, branches, status, log…).
It hosts nothing itself: a folder pulls from and pushes to an external remote (D-018).

## Model

```text
local working tree ──git push──► GitHub repo of the AI ◄──git/pull (API)── Leek Wars folder (per account)
```

- Each deployable AI has its own repo containing only its LeekScript sources
  ([AI repos](../repos/private.md)).
- On each account, the AI's folder is a clone of that repo. Private repos are reached with a
  read-only token scoped to that one repo.
- **Deploy** = push to GitHub, then the manager calls `git/pull` on the folder of every
  selected account and verifies the result (`git/status`, `git/log` head = pushed commit).
- **Edits made in the web editor** are committed there and pushed back by the manager
  (`git/commit` + `git/push`), or detected as a divergence and reported.
- The manager records which commit is live on which account and folder.

## Fallback

For accounts or folders without git, the manager can still sync by file writes (`ai/write`),
treating the local git commit as the source of truth.

All of these are account writes and follow [account write safety](account-safety.md); a
recurring deploy (for example "pull the validated commit on all accounts") can be pre-approved.
