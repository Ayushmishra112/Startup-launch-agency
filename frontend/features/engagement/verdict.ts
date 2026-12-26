export interface Verdict {
  decision: string | null;
  actions: string[];
  decisions: string[];
  risks: string[];
}

const DECISION = "Decision: ";
const ACTION = "30-day action: ";
const RISK = "Risk: ";

/** Reads the labelled lines the backend writes into the final review section. */
export function parseVerdict(highlights: string[]): Verdict {
  const take = (prefix: string) =>
    highlights.filter((line) => line.startsWith(prefix)).map((line) => line.slice(prefix.length));
  const decision = take(DECISION)[0];

  return {
    decision: decision ? decision.charAt(0) + decision.slice(1).toLowerCase() : null,
    actions: take(ACTION),
    decisions: highlights.filter((line) => ![DECISION, ACTION, RISK].some((prefix) => line.startsWith(prefix))),
    risks: take(RISK),
  };
}
