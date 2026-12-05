# Runtime decision and performance plan

## Decision

The current application is a Python Streamlit application. The authoritative QA engine is `presend_qa.py`; the Streamlit interface calls it directly. **V8 is not the runtime executing the QA rules.** V8-specific optimisation of this Python engine would therefore be technically incorrect.

Streamlit's browser interface runs in the user's browser, whose JavaScript engine may be V8 (for example, Chromium-based browsers). The application does not own or configure that engine. Browser-engine internals, JIT flags and garbage collection are not application-level tuning controls for this repository.

## Architecture boundary

- Keep the nine deterministic checks in the Python engine as the single source of truth.
- Keep Streamlit as the presentation and input layer.
- Do not introduce a second JavaScript rules engine or a Node service solely to claim V8 adoption.
- Do not move business decisions into browser-side JavaScript.
- If a future requirement needs custom browser-side interactions, use standard browser JavaScript and measure the result in supported browsers. The server-side Python engine remains authoritative.
- Any future JavaScript implementation of a rule must be non-authoritative and protected by cross-language parity tests against the Python engine.

## Engineering hardening delivered on this branch

- Parse local send times strictly as `HH:MM`; malformed times fail closed.
- Compare parsed time values rather than relying on lexicographic string comparison.
- Make unsubscribe and legal-footer attribute matching case-insensitive and tolerant of whitespace and either quote style.
- Make missing or malformed check inputs fail closed at the affected check.
- Preserve the nine existing checks, their severity levels, and the PASS/BLOCK semantics.
- Add regression tests for time boundaries, invalid time values, incomplete payloads and HTML attribute variations.

## Performance strategy

This is a small deterministic rules engine with nine checks. Do not assume V8 or micro-optimisation is the bottleneck. Establish a Python baseline first:

1. Run the existing unit suite and record the commit SHA.
2. Benchmark `run(delivery)` with representative synthetic payload sizes and a repeatable iteration count.
3. Record median and P95 execution time, throughput, Python version, OS and payload size.
4. Profile only if the measured runtime is material to the user workflow.
5. Compare results after each optimisation using the same benchmark and environment.
6. Treat Streamlit page load and browser interaction latency as separate measurements from engine execution time.

No performance gain is claimed by the hardening changes; they primarily improve correctness and fail-closed behaviour.

## Release gates

- All unit tests pass in CI.
- The five synthetic example outcomes remain unchanged.
- New malformed-input and boundary tests pass.
- The UI still reports nine checks and exports JSON/CSV evidence.
- No CRM connection, customer data, activation endpoint or production permission is introduced.
- Human review remains mandatory; PASS is not send authorisation.

## Future V8 adoption gate

A Node.js/V8 component should be considered only when a concrete requirement establishes a need for JavaScript execution outside Streamlit's existing browser client. Before adopting it, define the workload, interface contract, security boundary, deployment cost, operational owner and cross-language parity suite. Otherwise, the additional runtime would increase complexity without a demonstrated benefit.
