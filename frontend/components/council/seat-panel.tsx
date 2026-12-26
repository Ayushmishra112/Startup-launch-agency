import { papersAt, type CouncilView, type Seat } from "@/features/engagement/council";

const STATUS = { waiting: "Waiting", working: "Working", completed: "Done", error: "Not finished" } as const;

export function SeatPanel({
  client,
  idea,
  seat,
  turn,
  view,
  onClose,
}: {
  client: string;
  idea: string;
  seat: Seat;
  turn: number;
  view: CouncilView;
  onClose: () => void;
}) {
  const member = view.members.find((item) => item.id === seat.agentId);
  const section = papersAt(view, turn).includes(seat.id) ? view.sections.find((item) => item.id === seat.sectionId) : undefined;
  const said = view.events.slice(0, turn + 1).filter((event) => event.senderId === seat.agentId).at(-1);
  const name = member?.name ?? seat.name;

  return (
    <div className="doc" role="dialog" aria-label={seat.agentId ? name : "Your brief"}>
      <button aria-label="Close" className="x" onClick={onClose} type="button">×</button>
      {seat.agentId ? (
        <>
          <h2>{name}</h2>
          <small>
            {member?.title}
            {member?.confidence === undefined ? "" : `, ${member.confidence}% confidence`}
          </small>
          {member ? <p className="task">{STATUS[member.status]}: {member.currentTask}</p> : null}
          {section ? (
            <>
              <h3>{section.title}</h3>
              <small>
                {section.confidence === undefined ? "" : `${section.confidence}% confidence. `}
                {section.updatedAt}
              </small>
              <p>{section.summary}</p>
              <ul>
                {section.highlights.map((highlight, index) => (
                  <li key={index}>{highlight}</li>
                ))}
              </ul>
            </>
          ) : (
            <p>{said ? said.message : `${name} has not spoken yet.`}</p>
          )}
        </>
      ) : (
        <>
          <h2>Your brief</h2>
          <small>{client}</small>
          <p>{idea}</p>
        </>
      )}
    </div>
  );
}
