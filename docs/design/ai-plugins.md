# Compiled AI plugins

A LeekScript AI can be compiled ahead of time into a native shared library that the generator
loads at run time, so new AIs never require rebuilding the generator (D-012).

## Pipeline

```text
.leek sources ──leekscript-syntax/analysis──► typed IR ──leekscript-codegen (Cranelift)──► object file
object file + leekscript-runtime (static) ──link──► libai_<name>.so
```

`lsc compile --host <manifest> ai/main.leek -o libai_main.so`. Cranelift is the only native
backend, for both the JIT and AOT (D-011).

## ABI (`leekscript-abi`)

Plain `extern "C"` and `#[repr(C)]`; no Rust ABI crosses the boundary.

```c
uint32_t  lsai_abi_version(void);
const LsaiInfo* lsai_info(void);                       // name, language version, manifest hash, build id
LsaiInstance* lsai_new(const LsaiHostVTable* host, void* host_ctx, LsaiLimits limits);
LsaiStatus lsai_turn(LsaiInstance* ai, LsaiTurnCtx* turn);   // ops used, error info
void      lsai_drop(LsaiInstance* ai);
```

- `LsaiHostVTable` holds one function pointer per manifest function (by id) plus host services
  (debug output, RAM accounting, random draws routed through the engine RNG for determinism).
- Plugins are loaded only if `abi_version` and the manifest hash match.
- **Op counting** in compiled code may be approximate (per-block estimates); the VM remains the
  exact reference. A flag disables counting entirely for maximum training speed (D-011).
- Native Rust AIs can implement the same ABI, so private AIs can be distributed to lab workers
  as plugins without their source.

## Safety

A plugin is native code running in-process: only load plugins you built. Lab workers build
plugins locally from source bundles when possible, and check the content hash otherwise.
