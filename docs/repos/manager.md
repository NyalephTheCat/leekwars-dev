# leekwars-manager

Day-to-day account management. One application core, four front-ends (D-016). Runs **on
demand**: no background daemon; each front-end starts what it needs.

| Crate | Role |
|---|---|
| `manager-core` | Application layer: accounts, local workspace, sync, plans. Holds the [account write safety](../design/account-safety.md) model so every front-end inherits it |
| `manager-store` | Local state: SQLite (index, history, plans), TOML (config), AI working trees in git |
| `manager-protocol` | DTOs shared by server and frontend (native + WASM) |
| `manager-server` | axum server on 127.0.0.1 only: JSON API, serves the frontend, Host/Origin checks, per-process session key |
| `manager-web` | Leptos frontend (CSR). Talks through a `Transport` trait: HTTP in the browser, Tauri `invoke` on desktop. Embeds the viewer and a LeekScript editor (WASM toolchain) |
| `manager-desktop` | Tauri shell around the same frontend |
| `manager-tui` | ratatui front-end |
| `manager-cli` | `lw` binary (clap) |

Generator, lab, viewer and toolchain integrations are cargo features, so a plain account
manager builds light.

## Features

- **AI sync** through the site's git integration (see [AI sync through git](../design/ai-sync.md)).
- **Leeks and loadouts**: stats, capital, equipment, saved loadouts; apply validated builds.
- **Fights and garden**: launch garden fights, follow results, harvest fight records, history
  and statistics.
- **Registrations**: tournaments (solo, farmer, team), battle royale, events and boss runs,
  team compositions.
- **Inventory and market**: habs, crystals, owned items, craft and purchase planning.
- **Fight sharing**: replay a generated fight on the official server
  ([Sharing fights](../design/fight-sharing.md)).
- **Lab view**: queue jobs, watch progress, read the ledger (with the `lab` feature).

The CLI comes first for each feature; the UIs follow.
