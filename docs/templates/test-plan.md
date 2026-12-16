# Test plan: <title>

Issue: #<number>
Design: `docs/specs/<issue>-<slug>/design.md`

## Unit tests

- Parsing, encoding, state transitions, and boundary values.

## Contract and golden tests

- RFC examples, captured packets, and stable expected results.

## Integration tests

- Record the backend, protocol version, approved test endpoint alias and dataset.
- Verify the consuming application with the intended dependency revisions.

## Failure injection

- Timeout, disconnect, truncated response, restart, and retry exhaustion.

## Compatibility

- Previous public API and mixed-version behavior where applicable.

## Performance

- Define workload, baseline, variance, and failure threshold.

## Evidence

- Link CI runs, logs, checksums, and benchmark reports.
