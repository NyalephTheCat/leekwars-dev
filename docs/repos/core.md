# leekwars-core

Foundation types shared by every other Leek Wars repo. Small, stable, WASM-clean (except the
API client).

| Crate | Role |
|---|---|
| `leekwars-data` | Typed game data: weapons, chips, summons, components, hats/skins metadata, constants, level and capital rules. Dense ids (`WeaponId(u8)`, `ChipId(u8)`, …) indexing flat tables; names exist only at the edges. Loads **versioned data snapshots** at run time; an optional `baked` feature generates const tables from a pinned snapshot (D-008). |
| `leekwars-fightlog` | The official fight report and action-log format (serde types, reader/writer). Used by the generator (Exact profile emits it), the viewer, the manager and the API client. |
| `leekwars-api` | leekwars.com client: authentication (token from the environment, never logged), 5 req/s limiter, on-disk response cache, typed endpoints (data, farmers, leeks, AIs, git, fights, garden, tournaments, test scenarios, market). Async (reqwest + tokio); a small blocking facade for scripts. Multi-account. |
| `xtask` | `fetch-data` (refresh a data snapshot), snapshot diff between game versions, codegen for the `baked` tables. |

## Data snapshots

- A snapshot is the raw JSON of the site's data endpoints, stored under a version key
  (date + content hash). `leekwars-data` parses it into tables and exposes the version.
- Public repos commit **small fixture snapshots** needed by tests; full snapshots are fetched
  by `xtask fetch-data` rather than vendored.
- Game-update workflow: fetch, diff against the previous snapshot, and if the diff touches
  rules the engine implements in code (new effect type, changed formula), open an engine issue.

## Out of scope

Anything that simulates fights (generator) or stores account state (manager).
