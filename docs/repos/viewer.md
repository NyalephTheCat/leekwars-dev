# leekwars-viewer

Fight viewer as a reusable **Leptos component library** plus a standalone app (web and Tauri
desktop). The manager embeds the component (D-022).

| Crate | Role |
|---|---|
| `viewer-model` | Timeline model built from a fight log (`leekwars-fightlog`), optionally enriched by re-simulation |
| `viewer-render` | Canvas renderer: our own schematic 2D/isometric art; optional official sprites loaded at run time from leekwars.com for personal use, **never bundled** |
| `viewer-ui` | Leptos components: player, timeline, inspector panels |
| `viewer-app` | Standalone web app (trunk) and Tauri desktop shell |

## Features

- **Replay** of official fights and generated fights.
- **State inspector**: step action by action; every entity's stats, effects, cooldowns, line of
  sight and reachable cells at that moment. Requires the engine compiled to WASM and the fight
  re-simulated from its scenario.
- **AI debug overlays**: debug marks, logs, ops used per turn and, for AIs that report them,
  the plans they considered.
- **Compare**: two fights side by side, or ours vs official, with the first divergence
  highlighted (parity debugging).
- **What-if branching**: from any point, change an action and re-simulate from there (engine
  and LeekScript VM in WASM; the JIT is not available in the browser).
