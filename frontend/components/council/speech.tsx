import type { Seat } from "@/features/engagement/council";

export function Speech({ seat, name, verb, text, objection }: { seat: Seat; name: string; verb: string; text: string; objection?: boolean }) {
  const left = Math.max(14, Math.min(1440 - 454, seat.x - 220));
  return (
    <div
      className={`bubble ${objection ? "challenge" : ""}`}
      role="status"
      style={{ left, bottom: 700 - (seat.id === "mara" ? 300 : 318), "--tail": `${seat.x - left - 13}px` } as React.CSSProperties}
    >
      <div className="who">
        <b>{name}</b>
        <span>{verb}</span>
      </div>
      <p>{text}</p>
    </div>
  );
}
