"use client";

import { useEffect, useState, type CSSProperties, type ReactNode } from "react";

import {
  challengedAt,
  facesLeft,
  fitStage,
  isDecided,
  papersAt,
  SEATS,
  seatFor,
  thinkingAt,
  type CouncilView,
  type Face,
  type Seat,
  type SeatId,
} from "@/features/engagement/council";

const FACES: Face[] = ["calm", "talk", "think", "worry", "glad"];
const SEAL: Record<SeatId, string> = {
  you: "#9e2b1f", kai: "#35603a", amara: "#1f6f6a", theo: "#b07a1e", mara: "#a8322a",
  sofia: "#2a4a8f", jonas: "#53618a", elena: "#b9541f", rowan: "#5b3a6e",
};
const CANDLES = [198, 492, 948, 1243];

export const faceImage = (id: SeatId, face: Face) => `/council/${id}-${face}.webp`;

/** Whoever holds the floor. Before anything is said, that is the chair. */
export function speakerAt(view: CouncilView | undefined, turn: number): Seat | null {
  if (view && isDecided(view, turn)) return null;
  const event = view?.events[turn];
  return event ? seatFor(event.senderId) : seatFor("ceo");
}

function useStageFit(focusX: number) {
  const [fit, setFit] = useState<ReturnType<typeof fitStage> | null>(null);
  useEffect(() => {
    const update = () => setFit(fitStage(window.innerWidth, window.innerHeight, focusX));
    update();
    window.addEventListener("resize", update);
    return () => window.removeEventListener("resize", update);
  }, [focusX]);
  return fit;
}

function Paper({ colour, marked }: { colour: string; marked?: boolean }) {
  return (
    <svg viewBox="0 0 58 42" width="58" height="42" aria-hidden="true">
      <path d="M8 6h42v28H8Z" fill={marked ? "#fff0e8" : "#fdf6e3"} stroke={marked ? "#9e2b1f" : "#8a6a46"} />
      <path d="M15 13h28M15 19h28M15 25h18" stroke={marked ? "#9e2b1f" : "#8a6a46"} strokeWidth={marked ? 3 : 2} />
      <circle cx="46" cy="30" r="8" fill={colour} />
      <circle cx="46" cy="30" r="3.5" fill="#fff" opacity=".4" />
    </svg>
  );
}

export function CouncilStage({
  view,
  turn = 0,
  open,
  onSelect,
  children,
}: {
  /** Omitted on the start screen, where the council is only seated. */
  view?: CouncilView;
  turn?: number;
  open?: SeatId | null;
  onSelect?: (id: SeatId) => void;
  children: ReactNode;
}) {
  const speaker = speakerAt(view, turn);
  const decided = view ? isDecided(view, turn) : false;
  const papers = view ? papersAt(view, turn) : [];
  const thinking = view ? thinkingAt(view, turn) : [];
  const challenged = view ? challengedAt(view, turn) : [];
  const objecting = view?.events[turn]?.kind === "challenge";
  const focus = open ? SEATS.find((seat) => seat.id === open)! : (speaker ?? seatFor("ceo"));
  const fit = useStageFit(focus.x);
  const member = (seat: Seat) => view?.members.find((item) => item.id === seat.agentId);
  const nameOf = (seat: Seat) => member(seat)?.name ?? seat.name;

  return (
    <div className="viewport" style={{ height: fit?.height ?? 700 }}>
      <div
        className="stage"
        style={fit ? { transform: `translate(${fit.x}px, ${fit.y}px) scale(${fit.scale})` } : { visibility: "hidden" }}
      >
        <img alt="" className="scenery" src="/council/room.webp" />
        {SEATS.filter((seat) => seat.agentId).map((seat) => {
          const speaking = !open && speaker?.id === seat.id;
          const face: Face = decided
            ? "glad"
            : challenged.includes(seat.agentId!)
              ? "worry"
              : thinking.includes(seat.agentId!) ? "think" : "calm";
          return (
            <div
              className={`seat ${seat.id === "mara" ? "ceo" : ""} ${speaking ? "speaking" : ""} ${facesLeft(seat, speaker ?? seatFor("ceo")) ? "flip" : ""}`}
              data-seat={seat.id}
              key={seat.id}
              style={{ left: seat.x - (seat.id === "mara" ? 132 : 120) }}
            >
              {FACES.map((option) => {
                // A speaker's mouth moves by swapping between two faces.
                const role = speaking
                  ? option === "talk" ? "mouth-open" : option === (objecting ? "worry" : "calm") ? "mouth-shut" : "off"
                  : option === face ? "" : "off";
                return <img alt="" className={role} data-face={option} key={option} src={faceImage(seat.id, option)} />;
              })}
            </div>
          );
        })}
        <img alt="" className="scenery front" src="/council/table.webp" />
        {CANDLES.map((x) => (
          <i className="flame" key={x} style={{ left: x }} />
        ))}
        {SEATS.map((seat) => {
          const status = member(seat)?.status;
          return (
            <div className="card" key={seat.id} style={{ left: seat.x - 64 }}>
              <b>{nameOf(seat)}</b>
              {status === "error" ? (
                <span className="broken">{view?.engagement.status === "cancelled" ? "Stopped" : "Failed"}</span>
              ) : (
                <span>{seat.role}</span>
              )}
            </div>
          );
        })}
        {SEATS.filter((seat) => seat.id === "you" || papers.includes(seat.id)).map((seat) => (
          <button
            aria-label={seat.id === "you" ? "Your brief" : `${nameOf(seat)}'s paper`}
            className="scroll"
            disabled={!onSelect}
            key={seat.id}
            onClick={() => onSelect?.(seat.id)}
            style={{ left: seat.id === "you" ? 96 : seat.x - 29 }}
            type="button"
          >
            <Paper colour={SEAL[seat.id]} />
          </button>
        ))}
        {onSelect
          ? SEATS.filter((seat) => seat.agentId).map((seat) => (
              <button
                aria-label={`${nameOf(seat)}, ${seat.role}`}
                className="hit"
                key={seat.id}
                onClick={() => onSelect(seat.id)}
                style={{ left: seat.x - 66 }}
                type="button"
              />
            ))
          : null}
        {thinking.map((agent) => {
          const seat = seatFor(agent);
          return (
            <div aria-label={`${nameOf(seat)} is thinking`} className="dots" key={agent} role="img" style={{ left: seat.x - 28 }}>
              <i />
              <i />
              <i />
            </div>
          );
        })}
        {challenged.map((agent) => (
          <div
            aria-hidden="true"
            className="slip"
            data-to={seatFor(agent).id}
            key={`${agent}-${turn}`}
            style={{ "--from": `${seatFor("reviewer").x - 29}px`, "--to": `${seatFor(agent).x - 29}px` } as CSSProperties}
          >
            <Paper colour={SEAL.rowan} marked />
          </div>
        ))}
        {children}
      </div>
    </div>
  );
}
