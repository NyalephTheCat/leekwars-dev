# Sharing fights on the official server

A fight produced by our generator can be **replayed on the official server** through the
test-scenario API, giving a public official fight link other players can open (D-019).

## Flow

1. Take a generated fight (Exact profile): its scenario (entities, builds, AIs, map, seed, max
   turns, fight type) and our action log.
2. Build the official test scenario: `test-scenario/*` endpoints for leeks, teams, AIs, map
   (custom obstacles) and seed. Seed and map are carried over automatically.
3. The user sets the **presentation**: leek and farmer names, appearance (skins, hats), and
   chooses **builds and AIs** (the AIs must exist on the account).
4. Run it (`ai/test-scenario`), fetch the official log, and **compare with ours**: identical
   means an exact replay; otherwise the first divergence is reported (and is a parity bug to
   investigate in the viewer's compare mode).

## Constraints

- Explicit command only, rate-limited (5 req/s), never in loops; it is an account write and
  follows [account write safety](account-safety.md).
- Fights that cannot be expressed as a test scenario (some boss or event setups) are reported
  as not shareable rather than approximated.
