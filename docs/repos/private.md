# AI repos and private data

## One repo per deployable AI

Each LeekScript AI that runs on an account lives in **its own small repo containing only its
LeekScript sources** (and a README). This repo is the git remote the Leek Wars editor pulls
from (see [AI sync through git](../design/ai-sync.md)).

- Public AIs: e.g. `leekwars-verdant`.
- Private AIs: one private repo each (none yet: new AIs come after the generator, D-026).
  The Leek Wars folder reaches it with a **read-only token scoped to that single repo**: a
  leak would only expose code that already sits on the Leek Wars server (D-018).

## `leekwars-private`

Private workspace for everything that is not deployable AI code:

- `crates/`: private Rust crates (native AIs, experiments, private lab tooling) depending on
  public crates via crates.io or git tags.
- `suites/`, `scenarios/`: lab suites, gates, scenario sets.
- `data/fights/` (fight corpus: monthly `YYYY-MM.jsonl.zst` files of raw `fight/get`
  responses, provenance id sets) and `data/game/` (versioned game data snapshots); formats in
  the [leekwars-core book](https://nyalephthecat.github.io/leekwars-core/formats.html).
- later: `models/`, `tune/`, `ledger-exports/`. Large files go through **git LFS** (D-023).
- AI repos are referenced as git submodules or cloned by the umbrella `justfile`, not copied.

### LFS hygiene

GitHub's free LFS quota is small (about 1 GB storage and 1 GB monthly bandwidth on a personal
account). Compress fight records (`zstd`), keep raw API harvests outside LFS (re-fetchable),
and prune obsolete model checkpoints. `.gitattributes` tracks `*.zst`, `*.mpk`, `*.bin`,
`*.onnx`, `*.safetensors`.

Secrets (API tokens) are never committed: `.env` is git-ignored everywhere.
