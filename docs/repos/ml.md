# leekwars-ml

Machine-learning framework on top of the generator and the lab. Kept in its own repo because
`burn` and GPU backends are heavy builds (D-021). Trained models are private data.

Stack: **pure Rust first** with `burn`; CPU backend now, wgpu/ROCm when the AMD GPU arrives
(no CUDA assumption). Python only through the generator's PyO3 bindings, if a tool is truly
missing in Rust.

| Crate | Role |
|---|---|
| `ml-env` | `Env`/`Agent` traits over the engine step API; observation and action encodings; vectorised rollouts |
| `ml-data` | Datasets from fights: harvested official fights, generated fights, AI traces (decisions + context) |
| `ml-imitation` | Behaviour cloning from strong AIs and top players' fights |
| `ml-rl` | Self-play RL (PPO first) on the Fast profile, league of past policies |
| `ml-search` | Search + learned value/policy (AlphaZero-style), using `lab-search` |
| `ml-evo` | Evolution over parametric policies (CMA-ES, MAP-Elites), shared with `lab-tune` |
| `ml-distill` | Knowledge transfer: feature importance, extracted rules, small distilled models that can be emitted as LeekScript |
| `ml` (bin) | CLI: train, evaluate (through `lab-arena`), export |

Models enter the lab as ordinary controllers, so they compete in the same arenas and
scorecards as hand-written AIs.

Putting a learned AI on the real servers (within op and RAM limits) is a stretch goal; the
fallback is hand-written LeekScript informed by what the models learned.
