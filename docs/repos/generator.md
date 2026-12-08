# leekwars-generator

The fight engine. Target: **at least 2× the throughput of the C port** (`leekwars-generator-c`)
on the same machine in the Fast profile, while the Exact profile stays bit-exact with the
official Java generator.

| Crate | Role | WASM |
|---|---|---|
| `leekwars-engine` | State, maps, line of sight, pathfinding, effects, summons, plants, every fight type. `Fight<P: Profile>` with `Exact` and `Fast` profiles. Step API: `legal_actions`, `apply`, `clone` | yes |
| `leekwars-controller` | Language-neutral AI interface (`Controller`, `TurnCtx`) and the **fight-function catalogue** (names, signatures, op costs, semantics), exported as a `leekscript-host` manifest | yes |
| `leekwars-ls` | LeekScript binding: implements the host for the engine; runs AIs in the VM, through the JIT, or from compiled plugins | VM only |
| `leekwars-scenario` | Scenario format (entities, builds, AIs, map, seed, fight type), loader, single-fight runner | yes |
| `leekwars-batch` | Parallel batch runner (rayon, thread-per-core, reusable scratch buffers) | no |
| `leekwars-gen-capi` | C ABI over the generator (cdylib + header) | no |
| `leekwars-gen-py` | Python bindings (PyO3, maturin) | no |
| `leekwars-gen-wasm` | wasm-bindgen package (used by the viewer) | yes |
| `leekwars-gen` (bin) | CLI: run scenarios, batches, benches, replay checks | no |
| `xtask` | Java oracle (fetch-and-patch), parity vectors, benchmarks | — |

## Milestone 1 scope

All **eight official fight types** before LeekScript work starts (D-009): solo, farmer, team,
battle royale, boss, war, chest hunt, colossus. Summons, plants (including awakened plants that
act mid-turn) and boss mobs included. The data model is N entities / N teams from the start.

Until the LeekScript binding exists, fights are driven by native Rust controllers (scripted
baselines) and by replaying official action logs.

## Parity

- **Exact**: same seed + same inputs ⇒ same action log as the Java generator. Emits the
  official log (`leekwars-fightlog`).
- **Fast**: statistically equivalent outcomes; may change the RNG, skip logs, reorder
  independent draws. Every Fast shortcut has an equivalence test against Exact.
- The **Java oracle** is a fetch-and-patch harness: `xtask oracle` clones the upstream
  generator at a pinned commit, applies our harness, builds it, and produces golden vectors
  (RNG streams, fights from scenarios). Runs locally and nightly in CI (D-007).

See [Engine profiles, versions and WASM](../design/engine.md).

## Performance principles

- No heap allocation during a Fast fight; fixed-capacity arrays and arenas.
- `State` is plain data (indices, no `Rc`), so `clone` is a memcpy and fights are `Send`.
- Per-map precomputation (neighbours, distances, LOS bitsets) shared read-only.
- `unsafe` only where profiling shows a win, isolated, with `// SAFETY:` comments and tests.
