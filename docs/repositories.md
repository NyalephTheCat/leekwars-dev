# Repositories and dependencies

## Map

```text
              leekscript-rs ──────────────┐     (language toolchain, host-agnostic)
                                          ▼
leekwars-core ──────────────────► leekwars-generator ──► leekwars-lab ──► leekwars-ml
   │  (data, fight log, API)              │                   │
   │                                      ▼                   │
   ├────────────────────────────► leekwars-viewer             │
   │                                      │                   │
   └────────────────────────────► leekwars-manager ◄──────────┘
                                          ▲
            private repos (AIs, data) ────┘  depend on anything; nothing depends on them
            leekwars-dev                     docs + dev setup; no code dependencies
```

| Repo | Visibility | Depends on |
|---|---|---|
| `leekwars-core` | public | — |
| `leekscript-rs` | public | — |
| `leekwars-generator` | public | core, leekscript |
| `leekwars-lab` | public | core, generator (leekscript transitively) |
| `leekwars-ml` | public | core, generator, lab |
| `leekwars-viewer` | public | core, generator (WASM build), leekscript (VM, WASM) |
| `leekwars-manager` | public | core; generator, lab, viewer, leekscript behind cargo features |
| `leekwars-<ai>` | public or private | nothing (LeekScript sources only) |
| `leekwars-private` | private | anything |

## Rules

- **No cycles between repos.** If two repos need the same type, it moves down (usually into
  `leekwars-core`, or into `leekscript-host` for language-level contracts).
- **`leekscript` never depends on Leek Wars crates.** Fight functions reach it as a host
  manifest ([Host interface](design/host-interface.md)).
- **Core engine and toolchain crates are WASM-clean**: no threads, filesystem, network or
  native-only dependencies in `leekwars-data`, `leekwars-fightlog`, `leekwars-engine`,
  `leekwars-controller`, `leekscript-{syntax,analysis,host,runtime,vm}`. Parallelism,
  file loading and JIT live in separate crates or behind features (D-010).
- **No HTTP below the API client.** Only `leekwars-api` and the front-ends talk to the network.
- **Async only at the edges**: I/O crates use tokio (reqwest, axum); the engine and toolchain
  are synchronous and runtime-free (D-016).
- **Front-ends are thin**: CLI, TUI, web, desktop and language bindings contain no domain logic.
- **Nothing depends on private repos.**

## Naming

Repos and crates use descriptive `leekwars-*` / `leekscript-*` names, marked *unofficial* in
their descriptions (D-002). Inside a repo, crates share the repo's prefix where it is useful
on crates.io (`leekscript-vm`) and use shorter names for internal, unpublished crates
(`manager-core`, `xtask`).

Each repo is one Cargo workspace; crates inside a repo share one version and are released
together.
