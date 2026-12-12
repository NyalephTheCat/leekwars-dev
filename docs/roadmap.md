# Roadmap

Order follows the dependency graph: foundations → generator → LeekScript → lab → manager,
with viewer and ML once their inputs exist (D-025). Each phase becomes a milestone in the
GitHub Project.

## P0 — Foundations · done 2026-12-08

- `leekwars-dev`: this book, `justfile`, cargo config template, reusable CI.
- `leekwars-private` (LFS): raw site data imported in a new layout: 2,696 fight records and the
  2026-12-06 game data snapshot. AIs not migrated (D-026).
- `leekwars-core`: `leekwars-data` (typed tables, generated code enums, level/capital rules,
  snapshot diffs and directories), `leekwars-fightlog` (lossless records and action log,
  corpora), `leekwars-api` (async client), `xtask` (`fetch-data`, `diff-data`, `gen-codes`,
  `fixtures`).

**Exit**: a pinned snapshot loads into typed tables; the fight log round-trips real fights.
**Result**: the full snapshot loads with no unmodelled field; all 2,696 fights round-trip with
every action and code recognised.

## P1 — Generator milestone 1

- `leekwars-engine` with Exact + Fast profiles, all eight fight types, summons, plants, mobs.
- Log replay controller; native scripted controllers.
- Java oracle (fetch-and-patch) with RNG vectors and scenario fights; nightly CI.
- `leekwars-batch`, `leekwars-gen` CLI, benchmarks.

**Exit**: Exact replays a corpus of real fights of every type with zero divergence; Fast passes
its equivalence tests; throughput ≥ 2× the C port on the same machine.

**Status (2026-12-08)**: done except the Java oracle, which moves to P2 (generator G-008).
Exact replay of **all 2,696 fights** of the corpus (every fight type, fixed maps included);
throughput 51.8k fights/s on one core (1.95× the C port) and 355k on 12 threads (2.24×).
Rules specified clean-room in the generator's `docs/rules/`.

## P2 — LeekScript

- Syntax, analysis (official diagnostics parity), host manifest, runtime, VM with exact ops.
- `leekwars-controller` catalogue → manifest; `leekwars-ls` binding.
- Conformance suite from the upstream harness (fetch-and-patch).

**Exit**: real AIs run in our generator with op counts and errors matching the official
generator on oracle fights.

**Status (2026-12-09)**: done. `leekscript-rs` v0.3.0 implements **v1 to v5** (D-032, D-034),
matching LeekScript `87f304f`, the version the official generator pins: conformance v1
2,344/2,345, v2–v5 100%, operation counts exact on every case. Java oracles for the language and
for the generator (fetch-and-patch). `leekwars-controller` + `leekwars-ls` play fights exactly
like the official generator — fight log, per-run operations, AI logs, registers, winner — on
428/428 function probes, verdant (400/400), the owner's private AI (200/200) and the validation
AIs.

## P3 — Native compilation and tooling

- Cranelift JIT and AOT, `leekscript-abi` plugins, `lsc compile`.
- `leekscript-ls`, formatter, VS Code extension, Neovim setup.
- C ABI, Python and WASM bindings for the toolchain and the generator.

**Status (2026-12-09)**: done (`leekscript-rs` v0.5.0). Cranelift JIT and AOT plugins
(`leekscript-aot`, `lsc compile`) are bit-for-bit equal to the interpreter (conformance and fuzz
differentials, exact oracle fights); verdant fights run 2.4× faster than the Java generator with
the JIT, a plugin loads in 0.6 ms. `leekscript-fmt` (token-exact, comment-preserving),
`leekscript-ls`, `lsc`, a VS Code extension and a Neovim guide. WASM, Python and C ABI bindings
over JSON layers in both repos (D-037). Not yet: a VS Code marketplace package, plugins on macOS
and Windows.

## P4 — Lab

- Arena, ledger (PostgreSQL), sequential matches, scorecards, tuning, loadout search.
- Distributed jobs across machines; ladder simulation.

## P5 — Manager

- CLI first: accounts, AI sync through git, leeks and loadouts, fights and garden,
  registrations, inventory and market, fight sharing.
- Then server + Leptos web app, Tauri desktop, TUI.

## P6 — Viewer

- Replay, state inspector (engine in WASM), debug overlays, compare, what-if branching;
  embedded in the manager.

## P7 — ML

- Env and datasets, imitation, self-play RL, search + learned value, evolution; GPU backend when
  the hardware arrives.
- Adversary for builds (owner, 2026-12-13): a model that learns to compose opponent teams and
  builds (any fight type) that beat our loadouts, to find their flaws; follows the evolved
  counter-build stage of the lab loadout search.

## Later

- Other AI languages through the reserved controller slot.
- ~~Older LeekScript versions~~ — done in P2 (D-034).
