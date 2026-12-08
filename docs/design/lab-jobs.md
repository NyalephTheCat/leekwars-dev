# Distributed lab jobs

Heavy lab and ML work runs on **several machines** sharing one **PostgreSQL** queue (D-020).

## Pieces

- **PostgreSQL** on one home machine: jobs, leases, results, and the ledger.
- **Bundles**: self-contained, content-addressed archives with everything a job needs: AI
  sources (or plugin binaries for sourceless private AIs), suite, data snapshot, engine
  version. Stored as blobs in Postgres (or on S3-compatible storage if they grow).
- **Workers** (`lab worker`): started on demand on each machine; claim jobs with
  `SELECT … FOR UPDATE SKIP LOCKED`, hold a lease with heartbeats, compile AIs locally with
  Cranelift, run fights with `leekwars-batch`, write results.
- **Coordinator** (`lab jobs …`, started on demand): splits a request (a match, a scorecard, a
  tuning step) into jobs, waits for results, aggregates, and decides the next step (for
  sequential tests and tuning).

## Rules

- Jobs are deterministic given (bundle hash, seeds); a job whose lease expires is retried
  elsewhere without changing results.
- Workers refuse bundles whose engine version differs from their own build.
- Results carry data version and engine version (see [leekwars-lab](../repos/lab.md)).
- The database is reachable only on the local network or through an SSH tunnel; credentials
  come from the environment.
