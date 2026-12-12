# Decisions log

Project-wide decisions and why they were made. New entries go at the bottom; an entry is never
silently rewritten. If a decision changes, add an entry that supersedes it and mark the old one
`Superseded by D-xxx`. Repo-local decisions live in each repo's own book.

Format: **D-xxx — title** · date · status (`accepted`, `proposed`, `superseded`).

---

## D-001 — Full rewrite into a new structure · 2026-12-08 · accepted

A first single-workspace prototype (engine, LeekScript VM/JIT/AOT, API client, lab, loadout
search, ML experiments, local web manager) is kept only as a reference for rules and lessons.
The new project is written from scratch in the structure below.

## D-002 — Domain repositories on a personal account · 2026-12-08 · accepted

About seven repositories split by domain, each one a Cargo workspace of several crates, hosted
on the owner's GitHub account. Names: `leekwars-*` / `leekscript-*`, described as unofficial.
Reasons: public vs private code, independent releases, build and CI isolation, reuse by other
players, compartmentalisation. Rejected: one monorepo (mixes visibilities, heavy builds), one
repo per crate (too many releases to coordinate).

## D-003 — Visibility · 2026-12-08 · accepted

Public: LeekScript toolchain, fight generator, game data and API client, lab, ML framework,
viewer, manager, this umbrella. Private: private AIs (one repo each) and private data
(`leekwars-private`).

## D-004 — Clean-room public code · 2026-12-08 · accepted

The upstream generator and LeekScript repos ship no licence; the official client is GPL-3.0.
Public code is written from the game rules and observed behaviour, not transliterated from
upstream sources. Upstream code is never committed: the Java oracle is a **fetch-and-patch**
harness that clones upstream at a pinned commit and applies our own harness code; only our
harness and the vectors it produces are committed. Official art is never bundled.

## D-005 — Hybrid cross-repo dependencies · 2026-12-08 · partly superseded by D-041

Public crates are published on crates.io (semver); before a crate's first release, consumers
use git dependencies pinned by tag. Locally, an umbrella directory holds all checkouts and a
generated `.cargo/config.toml` patches dependencies to the local paths. Rejected: private
registry (operational cost), git-only (no semver), submodules (lockstep everywhere).

## D-006 — Tooling and licence · 2026-12-08 · accepted

Pinned `rust-toolchain.toml`, edition 2024, `just` + `cargo xtask`, reusable CI workflows and
shared configs in `leekwars-dev`, `release-plz` and `cargo-semver-checks` for releases.
Public code is dual-licensed MIT OR Apache-2.0.

## D-007 — Engine parity: Exact and Fast profiles · 2026-12-08 · accepted

`Fight<P: Profile>` with `Exact` (bit-exact with the Java generator, official log) and `Fast`
(statistically equivalent) built together; every Fast shortcut has an equivalence test. The
Java oracle is the parity gate, run locally and nightly in CI.

## D-008 — Game versions and data · 2026-12-08 · accepted

Rule code tracks the current game; items, constants and balance come from versioned data
snapshots. Snapshots load at run time by default; an optional baked build generates const
tables. Rejected: rule sets gated by game version (too many code paths for the value).

## D-009 — Generator milestone 1 covers every fight type · 2026-12-08 · accepted

Solo, farmer, team, battle royale, boss, war, chest hunt and colossus, with summons, plants and
mobs, before LeekScript work starts.

## D-010 — WASM-clean core crates · 2026-12-08 · accepted

Data, fight log, engine, controller and the toolchain's syntax, analysis, host, runtime and VM
build for `wasm32-unknown-unknown`: no threads, filesystem, network or clocks in them. Needed by
the viewer (state inspector, what-if), the manager's editor and the WASM bindings.

## D-011 — LeekScript scope and backends · 2026-12-08 · accepted (version scope superseded by D-032)

Current language version only, with a versioned front-end. Backends: a bytecode VM with exact
op counting (the reference) and **Cranelift only** for native code (JIT and AOT plugins).
Compiled code may count ops approximately; counting can be disabled for training. Rejected for
now: transpiling to Rust (second backend to maintain, slow compiles).

## D-012 — Compiled AI plugin ABI · 2026-12-08 · accepted

Compiled AIs are shared libraries with a stable `extern "C"` ABI (`leekscript-abi`): version
check, host function table, manifest hash. Native Rust AIs may implement the same ABI.

## D-013 — Language-neutral fight functions; other languages reserved · 2026-12-08 · accepted

The fight-function catalogue is described once in `leekwars-controller` and exported as a
LeekScript host manifest. Other AI languages (the official site also runs TypeScript and Python
AIs) get a reserved controller slot; none is implemented yet.

## D-014 — Diagnostics and editors · 2026-12-08 · accepted

The analyzer reproduces the official errors and warnings (oracle-tested) plus opt-in lints of
our own. Language server targets: VS Code (extension), Neovim, and the manager's in-browser
editor (WASM).

## D-015 — Bindings · 2026-12-08 · accepted

Toolchain and generator are exposed through a C ABI, Python (PyO3) and WASM, as thin crates
over the Rust libraries.

## D-016 — Manager architecture · 2026-12-08 · accepted

One application core with four front-ends: CLI, TUI (ratatui), local web app (axum + Leptos)
and desktop (Tauri around the same Leptos frontend). Runs on demand, no daemon. Local state:
SQLite + TOML + git working trees. I/O crates are async (tokio); engine and toolchain are
synchronous.

## D-017 — Account write safety · 2026-12-08 · accepted

Every account write goes through plan → confirm in `manager-core`; recurring actions can be
pre-approved in config with explicit scope and limits.

## D-018 — AI sync through the site's git client · 2026-12-08 · accepted

The Leek Wars editor is a git client per AI folder (no hosting). Each deployable AI has its own
repo (sources only) as the folder's remote; private ones are reached with a read-only token
scoped to that repo. The manager deploys by pushing and then calling `git/pull` per account.

## D-019 — Sharing generated fights · 2026-12-08 · accepted

A generated fight can be replayed on the official server through the test-scenario API (seed,
custom map and max turns carried over; names, looks, builds and AIs set by the user) as an
exact replay, verified against our log.

## D-020 — Distributed lab on PostgreSQL · 2026-12-08 · accepted

Lab jobs run on several machines sharing a PostgreSQL queue (`FOR UPDATE SKIP LOCKED`, leases)
and ledger, with self-contained content-addressed bundles. Rejected: SQLite on a shared folder
(unsafe concurrent writes); SSH fan-out and always-on HTTP workers (a shared queue was preferred).

## D-021 — ML in its own repo · 2026-12-08 · accepted

`leekwars-ml` (burn, pure Rust first; CPU now, wgpu/ROCm later, no CUDA assumption) supports
imitation learning, self-play RL, search + learned value, and evolution. Trained models are
private.

## D-022 — Viewer in its own repo · 2026-12-08 · accepted

Leptos component library + standalone app: replay, state inspector, AI debug overlays, compare,
what-if branching. Own schematic art; official sprites only loaded at run time for personal
use, never bundled.

## D-023 — Private data in git LFS · 2026-12-08 · accepted

`leekwars-private` versions suites, scenarios, models and fight records, large files through
git LFS (mind the quota: compress, keep re-fetchable data out).

## D-024 — Docs and tracking · 2026-12-08 · tracking superseded by D-041

One mdBook per repo (`docs/`), published on GitHub Pages; this book for cross-repo topics.
Work tracked with GitHub Issues and one GitHub Project across repos.

## D-025 — Build order · 2026-12-08 · accepted

Foundations → generator (all fight types, oracle parity, throughput) → LeekScript → native
compilation and tooling → lab → manager → viewer → ML. See [roadmap](roadmap.md).

## D-026 — Nothing is copied from the prototype · 2026-12-08 · accepted

Prototype code (Rust and LeekScript) may be read for facts (data field meanings, API quirks,
rules), never copied; every module is redesigned. Only raw site data was imported into
`leekwars-private`, in a new format. The prototype's LeekScript AIs are not migrated: new AIs
are written once the new generator and toolchain can test them, so no per-AI repo exists yet
(verdant keeps its existing public repo).

## D-027 — Typed codes, crates over custom macros · 2026-12-08 · accepted

Numeric codes are modelled as Rust enums (`#[repr(i64)]` with `num_enum`, a catch-all `Other`
variant keeps unknown codes) and flag sets as `bitflags` types. Repetitive types use generics
(e.g. `Id<T>`) or generated code, not `macro_rules!` of our own.

## D-028 — Game code enums are generated from LeekScript constants · 2026-12-08 · accepted

Every LeekScript constant group that names game codes (effect types, areas, launch types,
entity types, use results, fight types and contexts, states, map themes, effect targets and
modifiers) is turned into Rust types by `leekwars-core`'s `xtask gen-codes` from a data
snapshot, committed, and checked in CI. Other repos use these types rather than redefining
codes.


## D-029 — Generator validation: replay the real corpus, then the Java oracle · 2026-12-08 · accepted

Primary parity check: replay real fights (logged decisions in, everything the engine decides
itself — RNG draws, damage, effects, deaths — compared with the log). Secondary: the
fetch-and-patch Java oracle (OpenJDK from the system package manager) for generated scenarios
and RNG vectors.

## D-030 — Generator build order: vertical slice, then widen · 2026-12-08 · accepted

Solo first, exact end to end (map, start order, moves, every weapon and chip effect, summons)
against every solo fight of the corpus; then farmer and team, battle royale, then boss, war,
chest hunt and colossus.

## D-031 — Engine state: entities as plain structs · 2026-12-08 · accepted

A fixed-capacity array of plain `Entity` structs plus a map with precomputed tables; the whole
state is plain data, so a clone is a memory copy. Rejected: struct-of-arrays (harder to read and
debug against logs, for a gain to be measured later), ECS crates (heavier clones, less
predictable performance).

## D-032 — LeekScript v4 and v5 from the start · 2026-12-08 · accepted

Supersedes the version part of D-011 ("current version only"). The toolchain implements
LeekScript **v4 and v5** from the first version: the lexer, parser, analyzer and runtime take the
language version as a parameter, and both versions are checked against the conformance cases
extracted from the official test suite (≈ 5,750 v4 and ≈ 5,300 v5 cases). Older versions stay
possible through the same parameter.

## D-033 — The LeekScript toolchain repository is `leekscript-rs` · 2026-12-08 · accepted

`leekscript` on the owner's account is a fork of the official repository; the toolchain lives in
`leekscript-rs`. Crate names keep the `leekscript-*` prefix (`leekscript-syntax`, …).

## D-034 — LeekScript v1 to v3 conformance too · 2026-12-08 · accepted

Extends D-032: after v4 and v5, the toolchain also implements **v1, v2 and v3** (the version is
already a parameter everywhere). Conformance cases: 2,327 for v1, 3,264 for v2, 3,514 for v3
(615 exist only for v1–v3); the Java oracle agrees with all of them. The differences of the old
versions are specified in `leekscript-rs/docs/spec/legacy.md` first, then implemented crate by
crate.
Implemented 2026-12-08: v1 99.96%, v2 99.94%, v3 99.89% conformance, operation counts exact on
every `ops` case.

## D-035 — Clean-room continues after upstream became MIT · 2026-12-08 · accepted

`leek-wars/leekscript` and `leek-wars/leek-wars-generator` became MIT-licensed on 2026-12-08
(the official client stays GPL-3.0). D-004's practice is kept **by choice**: our code is written
from specs and observed behaviour, upstream is read for facts and run as an oracle, never ported
or committed. The legal reason in D-004 no longer holds for those two repos; the design reason
(our own Rust architecture, rewritten and rethought, D-026) does.

## D-036 — `unsafe` allowed in the JIT/plugin crates only · 2026-12-09 · accepted

Every workspace forbids `unsafe`. Calling Cranelift-compiled code and loading native AI plugins
cannot be done without it, so the crates that do exactly that (`leekscript-jit`, the plugin
loader) override the lint to `deny` and allow it locally with a `// SAFETY:` comment per block.
Everything else keeps `forbid`. Compiled code must reproduce the interpreter exactly (results,
errors, operation counts), checked differentially on the conformance suite and on oracle fights.

## D-037 — `unsafe` in the C ABI crates · 2026-12-09 · accepted

D-036 extends to `leekscript-capi` and `leekwars-capi`: exporting a C ABI needs `unsafe`
(`#[unsafe(no_mangle)]` symbols, raw C pointers). These crates set `unsafe_code = "deny"` and
allow it item by item; every `unsafe` block has a `// SAFETY:` comment and every exported
function a `# Safety` section; pointer handling stays in a few private helpers; panics are
caught at every entry point. The crates hold no logic: they wrap a JSON layer
(`leekscript-json`, `leekwars-scenario`) and are tested byte-equal to it. The PyO3 and
wasm-bindgen crates keep `forbid`.

## D-038 — The ledger runs in a user-level PostgreSQL cluster · 2026-12-09 · accepted

Refines D-020. The persistent ledger is a PostgreSQL cluster owned by the user, created with
`initdb` under `~/.local/share/leekwars/pg` and listening on `localhost:5433`, started and
stopped on demand (`just db-start` / `db-stop` in `leekwars-lab`); no system service, no sudo,
deletable as a folder. Other machines reach it through an SSH tunnel. Tests create throwaway
clusters in temporary directories.

## D-039 — Website (manager) before the next AI; the AI is a fresh rewrite · 2026-12-09 · accepted

Order of the next work: the manager (P5: CLI, then the local web app) first, then a new
LeekScript AI written from scratch in its own repository — the pre-restart `thorn` serves only
as a source of ideas (consistent with D-026). Lab ladder simulation comes later. Account actions
that API keys cannot do (market purchases, restats with admin potions, the forge, git clone and
checkout) are automated in the manager through a logged-in session.

## D-040 — No in-browser LeekScript editor · 2026-12-09 · accepted

The owner writes AIs in their own editor (VS Code / Neovim with `lsc lsp`); the manager's web app
does not embed a LeekScript editor. The WASM toolchain bindings stay available for the viewer and
other uses.

## D-041 — The process follows practice: tag pins automated, no issue tracker · 2026-12-12 · accepted

Practice since the restart: commits go straight to `main` after local checks, nothing is on
crates.io, consumers pin git tags bumped by hand, and no GitHub Issues or Project are used.
Hand-made pins drifted (the manager's CI was red for two days: a lab module missing from the
pinned tag, hidden locally by the umbrella's `[patch]`) and hand-made releases pushed a wrong
tag twice. So:

- Cross-repo dependencies stay **git tags** (crates.io stays possible later, D-005); crate
  versions now **equal the tag** (`Release X.Y.Z` commits).
- `lwdev` (this repo's `bin/`, `just release|bump-pins|pins|status`) does releases and pin
  bumps in worktrees outside the umbrella, with every step checked: green CI before and after
  the version bump, tag verified on the remote, pins aligned with what the pinned tags pin,
  a CI-like check before pushing a bump.
- Direct pushes to `main` are fine for single-repo changes checked locally; branches for long
  work. Progress is tracked in each repo's docs (roadmap, progress pages), not in issues.

Rejected: release-plz and a GitHub Project (unused overhead for one maintainer), a monorepo
(revisits D-002 for a problem tooling solves).

