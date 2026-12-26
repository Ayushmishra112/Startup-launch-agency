import { memberFor, sectionFor, stopById, stopState, type RouteView, type StopId } from "@/features/engagement/route";

export function StopDocument({
  id,
  idea,
  picked,
  view,
  onFollow,
  onSelect,
}: {
  id: StopId;
  idea: string;
  picked: boolean;
  view: RouteView;
  onFollow: () => void;
  onSelect: (id: StopId) => void;
}) {
  const stop = stopById(id);
  const member = memberFor(id, view);
  const section = sectionFor(id, view);
  const state = stopState(id, view);
  const hasText = id === "brief" || Boolean(section);
  const inputs = stop.builtOn.flatMap((from) => {
    const input = sectionFor(from, view);
    return input ? [{ title: stopById(from).title, summary: input.summary }] : [];
  });
  const meta = [
    member?.name,
    member?.title,
    hasText ? member?.currentTask.replace(/\.$/, "") : null,
    section?.confidence ? `${section.confidence}% confidence` : null,
    section?.updatedAt,
  ].filter(Boolean);

  return (
    <article className="doc">
      <h2>{stop.title}</h2>
      <p className="by">{meta.join(", ")}</p>
      {hasText ? (
        <>
          <p className="lede">{section ? section.summary : idea}</p>
          {section?.highlights.length ? (
            <ul className="bullets">
              {section.highlights.map((highlight, index) => (
                <li key={index}>{highlight}</li>
              ))}
            </ul>
          ) : null}
        </>
      ) : (
        <>
          <p className="lede">
            {state === "working" || state === "error"
              ? member?.currentTask
              : `${member?.name} starts when the work before it arrives.`}
          </p>
          {inputs.length ? (
            <>
              <p className="trace">Working from</p>
              <ul className="bullets">
                {inputs.map((input) => (
                  <li key={input.title}>
                    <b>{input.title}.</b> {input.summary}
                  </li>
                ))}
              </ul>
            </>
          ) : null}
        </>
      )}
      {stop.builtOn.length ? (
        <p className="trace">
          Built on
          {stop.builtOn.map((from) => (
            <button key={from} onClick={() => onSelect(from)} type="button">
              {stopById(from).title}
            </button>
          ))}
        </p>
      ) : null}
      {picked && view.engagement.status === "active" ? (
        <p className="trace">
          <button onClick={onFollow} type="button">
            Follow the live work
          </button>
        </p>
      ) : null}
    </article>
  );
}
