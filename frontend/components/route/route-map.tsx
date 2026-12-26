import {
  EDGES,
  edgeState,
  memberFor,
  RETURN_PATHS,
  returnTargets,
  STOPS,
  stopState,
  stopStatus,
  type RouteView,
  type Stop,
  type StopId,
} from "@/features/engagement/route";

const branchClass = (stop: Stop) => (stop.branch ? " branch" : "");
const position = (stop: Stop) => ({ left: `${stop.x / 13.44}%`, top: `${stop.y / 3.5}%` });

/** Without a view the map is drawn unlit, as a preview of the route. */
export function RouteMap({
  view,
  selected,
  onSelect,
}: {
  view?: RouteView;
  selected?: StopId | null;
  onSelect?: (id: StopId) => void;
}) {
  const targets = view ? returnTargets(view) : [];

  return (
    <nav className="map" aria-label="Route of the engagement">
      <svg viewBox="0 0 1344 350" aria-hidden="true">
        {EDGES.map((edge) => (
          <path className={`edge ${view ? edgeState(edge.from, edge.to, view) : "idle"}`} d={edge.d} key={`${edge.from}-${edge.to}`} />
        ))}
        {targets.map((id) => (
          <path className="back" d={RETURN_PATHS[id]} key={id} />
        ))}
      </svg>
      {targets.length ? <p className="backnote">Sent back once</p> : null}
      {STOPS.map((stop) => {
        if (!view) {
          return (
            <div className={`stop waiting${branchClass(stop)}`} key={stop.id} style={position(stop)}>
              <i className="dot" />
              <b>{stop.title}</b>
              <span className="who">{stop.role}</span>
            </div>
          );
        }
        const member = memberFor(stop.id, view);
        const status = stopStatus(stop.id, view);
        const sentBack = targets.includes(stop.id);
        return (
          <button
            aria-current={selected === stop.id ? "true" : undefined}
            aria-label={`${stop.title}, ${member?.name}, ${member?.title}, ${status}${sentBack ? ", sent back once" : ""}`}
            className={`stop ${stopState(stop.id, view)}${selected === stop.id ? " selected" : ""}${branchClass(stop)}`}
            key={stop.id}
            onClick={() => onSelect?.(stop.id)}
            style={position(stop)}
            title={member?.currentTask}
            type="button"
          >
            <i className="dot" />
            <b>{stop.title}</b>
            <span className="who">
              {member?.name}
              {sentBack ? <span className="sent">, sent back once</span> : null}
            </span>
            <span className="what">{status}</span>
          </button>
        );
      })}
    </nav>
  );
}
