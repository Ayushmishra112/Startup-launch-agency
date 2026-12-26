# Council table

## Intent
The product is a group of AI agents discussing a startup idea. The screen should look like that: a council seated at one long table, in the manner of Leonardo's The Last Supper, sharing what they think.

## Approaches
1. **Restyled dashboard.** Rejected.
2. **Route map of the work.** Built, then rejected after running it: large type, almost no imagery, no sense of anyone present.
3. **Council table (chosen).** Illustrated room and people, one speaker at a time. Approved from a clickable prototype.

## Behaviour
- Eight agents and the founder's chair sit along the table. The speaker is lit, talks and gets a speech bubble; the others turn to them.
- The discussion plays at reading pace, even when messages arrive faster. Back, pause, next and a marker per turn.
- A paper lands in front of an agent once they have delivered. Clicking a person or paper shows their status, task, confidence and section.
- A challenge from the reviewer slides a marked page to whoever is being sent back.
- The verdict appears once the run is complete and the discussion has played through. A run opened after it finished starts at the verdict.
- Below the table: the report and the transcript.
- Phones: the view pans to the speaker and the words appear under the table.

## Constraints
- No backend, API or event changes. No new runtime dependencies.
- Keep start, example brief, stop, retry, new brief and Markdown export.
- Characters are Open Peeps (CC0) drawn through react-peeps (MIT), baked to images by `frontend/scripts/bake-council.mjs`. Credits ship with the images.
- Reduced motion is respected.
