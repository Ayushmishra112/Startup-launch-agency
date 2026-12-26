import { faceImage } from "@/components/council/council-stage";
import { referenceTopic, seatFor } from "@/features/engagement/council";
import type { DiscussionEvent, ReportSection } from "@/types/engagement";

export const VERB = {
  assignment: "gives an assignment",
  finding: "reports",
  challenge: "objects",
  decision: "proposes",
  revision: "revises",
} as const;

/** Under the table: the finished pages, and everything said so far. */
export function Minutes({ sections, events }: { sections: ReportSection[]; events: DiscussionEvent[] }) {
  return (
    <section className="under">
      {sections.length ? (
        <div id="report">
          <h2>The report</h2>
          {sections.map((section) => (
            <article key={section.id}>
              <h3>{section.title}</h3>
              <small>
                {[
                  `Section ${Number(section.number)}`,
                  section.owner,
                  section.confidence === undefined ? null : `${section.confidence}% confidence`,
                  section.updatedAt,
                ]
                  .filter(Boolean)
                  .join(", ")}
              </small>
              <p>{section.summary}</p>
              <ul>
                {section.highlights.map((highlight, index) => (
                  <li key={index}>{highlight}</li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      ) : null}
      <div>
        <h2>What was said</h2>
        {events.map((event) => {
          const topic = referenceTopic(event.reference);
          return (
            <article className="min" key={event.id}>
              <img alt="" src={faceImage(seatFor(event.senderId).id, "calm")} />
              <div>
                <h3>{event.senderName}</h3>
                <small>
                  {event.senderTitle} {VERB[event.kind]}
                  {topic ? ` on ${topic.toLowerCase()}` : ""}, {event.timestamp}
                </small>
                <p>{event.message}</p>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
