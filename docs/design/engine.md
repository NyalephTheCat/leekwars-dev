# Engine profiles, versions and WASM

## Profiles: a type parameter

```rust
pub trait Profile: 'static {
    const EXACT_RNG: bool;   // Java LCG + exact draw order, or a faster RNG
    const LOG: bool;         // emit the official action log
    const STATS: bool;       // collect fight statistics
    type Log: LogSink;       // NullLog compiles away
}
pub struct Exact;
pub struct Fast;
pub struct Fight<P: Profile> { /* … */ }
```

Why a type parameter instead of cargo features: features unify across a build, so `Exact` and
`Fast` could not coexist in one test binary, and equivalence tests need both side by side.
Monomorphisation keeps the cost at zero (D-007).

Every rule is written once, generic over `Profile`. A `Fast` shortcut is added next to the
exact version and guarded by an equivalence test. Divergences are debugged by running both
profiles on the same seed and diffing state.

## Rules and data versions

- **Rule code tracks the current game.** Items, constants and balance values come from
  versioned data snapshots, so most balance patches need no code change (D-008).
- An old fight replays exactly only if its rules still match current code; test fixtures are
  frozen together with their data snapshot.
- Game data loading: run-time snapshot by default; optional `baked` const tables for benchmark
  and training builds.

## WASM

The engine crates build for `wasm32-unknown-unknown` (D-010): no threads, no filesystem, no
clocks in the core. Parallel batches live in `leekwars-batch`, file loading in the scenario
runner or the caller. CI builds the WASM-clean crates for `wasm32` on every PR.

## Fight types

Solo, farmer, team, battle royale, boss, war, chest hunt and colossus, with summons and plants,
are all milestone 1 (D-009). Fight type is configuration over an N-entity, N-team state.
