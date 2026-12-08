# Introduction

This book describes the architecture of an unofficial Rust toolkit for Leek Wars. It is the
second iteration: a first single-workspace prototype proved the ideas (an engine faster than
the C port, a LeekScript VM/JIT, a lab, a local manager) and is now used only as a reference.
Everything here is a **full rewrite** into domain repositories (D-001).

## Goals

- **Fight generation, fast**: every official fight type, bit-exact with the official Java
  generator when needed, and much faster when only statistics matter.
- **LeekScript toolchain**: compile AIs ahead of time into native plugins, expose the
  compiler and the generator as libraries (Rust, C, Python, WASM), and give editors a
  language server.
- **Lab and ML**: evaluate, tune and train AIs and builds at scale, across several machines.
- **Manager**: day-to-day account management (AIs, leeks, loadouts, fights, registrations,
  inventory) from a CLI, a TUI, a local web app and a desktop app.
- **Viewer**: replay, inspect, compare and branch fights.
- **Private AIs and data** stay private; everything else is public and reusable.

## Principles

1. **Repos split by domain and visibility**, each one a Cargo workspace of several crates
   (D-002, D-003).
2. **Dependencies flow one way** (see [Repositories](repositories.md)); the LeekScript
   toolchain knows nothing about fights, the engine knows nothing about HTTP.
3. **Clean-room public code**: written from the game rules, never transliterated from the
   unlicensed upstream Java or the GPL client (D-004).
4. **Measured parity**: the official generator is the oracle; every fast path is checked
   against the exact path (D-007).
5. **Libraries first, front-ends thin**: every UI, CLI and binding is an adapter over a
   library crate.

## Reading order

[Repositories](repositories.md) → the repo pages → the cross-cutting designs →
[Workflow](workflow.md) → [Roadmap](roadmap.md). The [decisions log](decisions.md) records
why each choice was made.
