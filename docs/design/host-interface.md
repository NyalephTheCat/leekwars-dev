# Host interface and controllers

Two seams keep the toolchain, the engine and future AI languages independent.

## 1. `leekscript-host`: what a program may call

A **host manifest** is data, not code:

```text
HostManifest {
  name, version, hash,                 // hash = identity of the contract
  functions: [ { id, name, params: [Type], ret: Type, op_cost: OpCost, since/until: LangVersion } ],
  constants: [ { name, value, since/until } ],
}
```

- The **analyzer** type-checks calls and computes op costs against a manifest.
- The **VM** dispatches calls by `id` through the runtime `Host` trait:
  `fn call(&mut self, id: FnId, args: &[Value], ops: &mut OpCounter) -> Result<Value, HostError>`.
- **Compiled code** calls through a `#[repr(C)]` function table built from the same manifest
  (see [Compiled AI plugins](ai-plugins.md)).
- The manifest hash is embedded in compiled plugins; a host refuses a plugin built for
  another contract.

The toolchain ships a tiny test host; it knows nothing about Leek Wars.

## 2. `leekwars-controller`: who plays a turn

The engine asks a **controller** to act whenever one of its entities has a turn:

```rust
pub trait Controller {
    fn start_fight(&mut self, ctx: &FightCtx) -> Result<(), AiError>;
    fn play_turn(&mut self, turn: &mut TurnCtx<'_>) -> Result<(), AiError>;
}
```

`TurnCtx` exposes the queries and actions of the **fight-function catalogue**: the official
fight functions (names, signatures, op costs, semantics) described once, in a
language-neutral form. The catalogue exports itself as a `leekscript-host` manifest; another
language runtime could bind to the same catalogue.

Controllers:

| Controller | Crate |
|---|---|
| Native Rust AIs (scripted baselines, search, ML policies) | `lab-search`, `ml-*`, private crates |
| LeekScript in the VM / JIT | `leekwars-ls` |
| Compiled AI plugins (`.so`) | `leekwars-ls` (LeekScript plugins), any crate implementing the ABI |
| Log replay (actions read from a real fight) | `leekwars-engine` |
| Other languages (TypeScript, Python, …) | **slot reserved**, no crate yet (D-013) |

Search and RL use the engine's step API (`legal_actions` / `apply` / `clone`) directly; it
crosses turn boundaries, including the opponents' turns.
