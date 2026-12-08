# leekwars-dev

Umbrella repository for an **unofficial** Rust toolkit around [Leek Wars](https://leekwars.com):
a fast fight generator, a LeekScript toolchain (VM, Cranelift JIT/AOT, language server), a
lab for evaluating and tuning AIs, an ML framework, a fight viewer and an account manager.

This repo holds no product code. It holds:

- **The architecture book** (`docs/`, mdBook): repository map, crate boundaries, cross-cutting
  designs, the decisions log and the roadmap. Start at [`docs/introduction.md`](docs/introduction.md).
- **The local dev setup**: a `justfile` that clones every repo side by side, and a cargo config
  template that makes all local checkouts build against each other (see
  [`docs/workflow.md`](docs/workflow.md)).
- Shared configuration and CI templates (added as the code repos are scaffolded).

## Repositories

| Repo | Visibility | Content |
|---|---|---|
| `leekwars-dev` | public | this umbrella: docs, dev setup, shared CI |
| `leekwars-core` | public | game data model, fight-log format, leekwars.com API client |
| `leekscript-rs` | public | LeekScript toolchain: parser, analyzer, VM, Cranelift JIT/AOT, plugin ABI, LSP, formatter, bindings |
| `leekwars-generator` | public | fast fight engine (Exact + Fast profiles), AI controllers, scenario runner, bindings |
| `leekwars-lab` | public | arenas, matches, scorecards, tuning, loadout search, ladder simulation, distributed jobs |
| `leekwars-ml` | public | ML framework (burn): imitation, self-play RL, search + learned value, evolution |
| `leekwars-viewer` | public | fight viewer: replay, state inspector, debug overlays, comparison, what-if |
| `leekwars-manager` | public | account manager: CLI, TUI, local web app, desktop app |
| `leekwars-verdant` | public | a LeekScript AI (deployable, one repo per AI) |
| private repos | private | private AIs (one repo each) and private data |

Repos are created as they are scaffolded; see the roadmap.

## Getting started

```sh
mkdir leekwars && cd leekwars
git clone git@github.com:NyalephTheCat/leekwars-dev.git
just -f leekwars-dev/justfile clone-all     # clones every repo next to leekwars-dev
just -f leekwars-dev/justfile link          # installs the local [patch] cargo config
```

Read the book locally with `mdbook serve` (needs `cargo install mdbook`).

## Licence

Dual-licensed under either of [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your
option. Not affiliated with Leek Wars; "Leek Wars" and its assets belong to their owners.
