# Route map redesign

## Intent
Replace the three-column dashboard with a view that shows how the work actually flows, and that answers the founder's question first once a run finishes.

## Approaches
1. **Restyle the three columns, same dark look.** Smallest change. Still reads as a generic dashboard. Rejected.
2. **Light theme, report-first columns.** More room for the report, same structure. Rejected.
3. **Route map (chosen).** Each specialist's deliverable is a stop, lines show what builds on what, a red line shows work sent back, and the finished run leads with the verdict. Approved from a clickable prototype.

## Goals
- Start screen: one large brief field over the unlit route.
- Running: route map, the selected stop's document, the discussion.
- Finished: verdict, route map, full report, discussion, Markdown export.
- Phone: the route runs vertically; choosing a stop scrolls to its document.

## Non-goals
No backend, API or event changes. No new runtime dependencies.

## Constraints
- Keep every action: start, example brief, stop, retry, new brief, export.
- Keep every field: client, idea, status, phase, connection, each agent's name, role, status, task and confidence, every message, every report section.
- Type: Overpass. Body text 14px or larger. White ground, ink `#10151c`, blue `#0857c3` for work in progress, red `#c4230f` for sent-back work and errors, yellow `#ffcb05` for the verdict only.
- No all-caps labels, status pills or glow. Reduced motion is respected.

## Decisions
- The route is fixed in the frontend and mirrors the backend's orchestration order.
- Any specialist can be sent back, so each has its own return line.
- The verdict is read from the review section's `Decision:`, `30-day action:` and `Risk:` lines. Without a `Decision:` line the screen shows the summary and all highlights.
- Internal ids in message references (`artifact-11`, `revision-product`) are not shown.
