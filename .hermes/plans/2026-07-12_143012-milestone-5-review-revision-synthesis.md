# Milestone 5 — Reviewer, Revision Loop, and CEO Synthesis

> **For Hermes:** Implement with strict TDD. Enforce one revision round and one revision per target in deterministic code.

**Goal:** Make the agency visibly challenge weak conclusions, route bounded corrections to the responsible specialist, re-review, and produce a provenance-backed CEO recommendation.

**Architecture:** Reviewer and CEO remain semantic agents behind typed schemas. A deterministic revision policy selects at most one request per target and one global pass. The orchestrator owns routing, reruns, artifact versioning, state, events, and completion.

## Tasks

1. TDD Reviewer prompt, allow-listed artifact context, findings, revision requests, and output schema.
2. TDD CEO final-synthesis context/output and synthesis method.
3. TDD revision policy: supported targets only, severity ordering, one request per target, one pass.
4. Add optional revision directives to specialist context schemas without leaking global transcript.
5. Build reviewer context from latest typed artifacts and explicit summaries/provenance.
6. Route targeted specialist reruns, persist version-2 artifacts linked to original + review request, and refresh report sections.
7. Run reviewer exactly once more after revisions; never recurse.
8. Persist final-review and CEO-recommendation artifacts with complete source IDs.
9. Project challenge, revision, review, and final decision into the existing live feed/report.
10. Verify contradiction fixture, routing, loop bound, versioning, provenance, terminal failures, and frontend compatibility.

## Non-goals

- SQLite, cancel/retry APIs, PDF export, deployment, and observability (Milestone 6)
- External web research
- Unlimited debate or autonomous graph mutation
