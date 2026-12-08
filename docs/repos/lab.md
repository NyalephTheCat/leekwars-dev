# leekwars-lab

Evaluation and optimisation of AIs and builds. Public framework; private suites, results and
AIs live in private repos.

| Crate | Role |
|---|---|
| `lab-arena` | Sequential matches (stop when decided), round robins, ratings (Bradley–Terry / Elo), scorecards per fight type, win-rate matrices |
| `lab-ledger` | Results store: every match, scorecard and tuning step with its inputs (AI hashes, data version, engine version, seeds). PostgreSQL schema + queries |
| `lab-tune` | Tuning of numeric AI constants (`@tune` annotations): SPSA, CEM, paired fights, confirmation runs |
| `lab-loadout` | Loadout model and validator (capital, items, slots by level), generators, MAP-Elites search, counter-pick (which loadout against which archetype) |
| `lab-search` | Native search baselines (beam, MCTS, expectimax) over the engine step API |
| `lab-ladder` | Ladder, tournament and matchmaking simulation at scale (talent, brackets, meta evolution) |
| `lab-jobs` | Distributed job model: job specs, self-contained bundles, coordinator and worker loops. See [Distributed lab jobs](../design/lab-jobs.md) |
| `lab` (bin) | CLI: `match`, `scorecard`, `matrix`, `tune`, `loadout`, `ladder`, `worker`, `jobs` |

## Inputs

- **AIs**: LeekScript sources (compiled to plugins on the worker), native Rust controllers,
  or plugins built from private crates.
- **Suites**: named sets of builds, maps and opponents (random builds, meta builds imported
  through `leekwars-api`, boss setups). Suites are versioned files in private repos.

## Rules

- A result is only comparable with results sharing its data version and engine version; the
  ledger stores both and refuses silent mixing.
- Tuning reads frozen copies of AI sources (content-addressed bundles), never live files.
