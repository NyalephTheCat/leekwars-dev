# leekscript

A LeekScript toolchain that is **host-agnostic**: it compiles and runs LeekScript programs
against whatever external functions a host declares. Leek Wars fights are one host among
others (tests, tooling, a playground).

Supports **versions 4 and 5** from the start (D-032); the version is a parameter of the lexer,
parser, analyzer and runtime, so older versions can be added the same way.

| Crate | Role | WASM |
|---|---|---|
| `leekscript-syntax` | Lexer, lossless syntax tree (comments and whitespace kept, for the formatter and LSP), typed AST view, versioned grammar | yes |
| `leekscript-analysis` | Name resolution, classes, types, constant folding, op-cost model, diagnostics | yes |
| `leekscript-host` | Host contract: a **manifest** (functions, constants, signatures, op costs, version availability) and the runtime `Host` trait. See [Host interface](../design/host-interface.md) | yes |
| `leekscript-runtime` | Values, integers and big integers, strings, arrays, maps, objects, standard library, RAM accounting. Shared by the VM and compiled code | yes |
| `leekscript-vm` | Reference bytecode interpreter: **exact op counting**, the ground truth for every other backend | yes |
| `leekscript-codegen` | Cranelift backend: JIT in-process, object files for AOT. Op counting may be approximate (D-011) | no |
| `leekscript-abi` | Stable C ABI for compiled AI plugins (`.so`/`.dll`/`.dylib`). See [Compiled AI plugins](../design/ai-plugins.md) | n/a |
| `leekscript-ls` | Language server (the `leekscript-lsp` name is taken on crates.io) | no |
| `leekscript-fmt` | Formatter on the lossless tree | yes |
| `leekscript-cli` | `lsc`: `check`, `fmt`, `run`, `ops` (profile), `compile` (→ plugin) | no |
| `leekscript-capi` | C ABI over the toolchain (cdylib + generated header) | no |
| `leekscript-py` | Python bindings (PyO3, maturin) | no |
| `leekscript-wasm` | wasm-bindgen package for browsers (manager editor, playground, viewer) | yes |
| `xtask` | conformance-suite import, oracle fetch-and-patch, release helpers | — |

## Diagnostics

The analyzer reproduces the **official errors and warnings** (same conditions, codes and
positions), checked against the official compiler through the fetch-and-patch oracle. Extra
lints (op hotspots, dead code, per-turn budget estimates) are ours and opt-in (D-014).

## Editors

- **VS Code**: a small TypeScript extension (`editors/vscode/`: grammar + LSP client),
  published to the Marketplace and Open VSX.
- **Neovim**: the `leekscript-ls` binary + an lspconfig snippet; optional tree-sitter grammar.
- **Manager editor**: the WASM build drives diagnostics and formatting in the browser editor.

## Testing

- Conformance suite: cases extracted from the upstream LeekScript test harness by the
  fetch-and-patch oracle (our recorded expectations are committed, upstream code is not).
- Differential testing: every backend runs the conformance suite against the VM.
- Fuzzing (`cargo-fuzz`) on the parser and the VM.
