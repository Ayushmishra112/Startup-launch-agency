import { activityLine, referenceTopic, type RouteView } from "@/features/engagement/route";
import type { DiscussionKind } from "@/types/engagement";

const KIND: Record<DiscussionKind, string> = {
  assignment: "Assignment",
  finding: "Finding",
  challenge: "Challenge",
  decision: "Decision",
  revision: "Revision",
};

const count = (total: number, noun: string) => `${total} ${noun}${total === 1 ? "" : "s"}`;

export function DiscussionList({ view }: { view: RouteView }) {
  const { events } = view;
  const challenges = events.filter((event) => event.kind === "challenge").length;
  const revisions = events.filter((event) => event.kind === "revision").length;

  return (
    <aside className="talk" aria-label="Agency discussion">
      <h2>Discussion</h2>
      <p className="count">
        {count(events.length, "update")}, {count(challenges, "challenge")}, {count(revisions, "revision")}
      </p>
      <p className="now" role="status">{activityLine(view)}</p>
      {[...events].reverse().map((event) => {
        const topic = referenceTopic(event.reference);
        return (
          <article className={`msg ${event.kind}`} key={event.id}>
            <header>
              <b>{event.senderName}</b>
              {event.senderTitle}, <time>{event.timestamp}</time>
            </header>
            <p>
              <em>{KIND[event.kind]}:</em> {event.message}
            </p>
            {topic ? <p className="topic">On {topic.toLowerCase()}</p> : null}
          </article>
        );
      })}
    </aside>
  );
}
