# Account write safety

Everything that changes the account (AI sync, loadouts and capital, garden fights,
registrations, purchases, test scenarios) goes through one mechanism in `manager-core`, so
the CLI, TUI, web and desktop front-ends behave identically (D-017).

## Plan → confirm

1. **Dry run** produces a *plan*: the exact list of API calls and the diff they cause (for
   example "equip X instead of Y on leek L", "spend 1 restat potion").
2. The plan gets an id and a hash of the inputs it was computed from.
3. **Confirm** executes a plan by id. Before executing, the plan is recomputed; if the account
   changed in the meantime, the hashes differ and nothing is written.
4. Plans expire (15 minutes) and execute at most once. Every executed plan is logged locally.

## Pre-approved actions

Recurring actions can be **pre-approved in config** (for example: daily tournament
registration, pulling a validated AI commit on all accounts). A pre-approval names the action
type, its scope (accounts, leeks) and limits (for example a maximum number of fights per day).
Anything outside it falls back to plan → confirm.

## Other rules

- API tokens stay in the process that owns the API client; they are never sent to a frontend,
  logged or committed.
- `--read-only` disables every write, local or remote.
- The local server listens on 127.0.0.1 only, checks `Host`/`Origin`, and requires a
  per-process session key on every API call.
