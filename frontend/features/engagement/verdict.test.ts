import { describe, expect, it } from "vitest";

import { parseVerdict } from "./verdict";

describe("parseVerdict", () => {
  it("splits the final review highlights into decision, actions, decisions and risks", () => {
    expect(
      parseVerdict([
        "Decision: Proceed With Conditions",
        "Start narrow",
        "30-day action: Recruit a cohort.",
        "Risk: Pricing is unproven",
      ]),
    ).toEqual({
      decision: "Proceed with conditions",
      actions: ["Recruit a cohort."],
      decisions: ["Start narrow"],
      risks: ["Pricing is unproven"],
    });
  });

  it("keeps every highlight when there is no decision line", () => {
    expect(parseVerdict(["The evidence is consistent"])).toEqual({
      decision: null,
      actions: [],
      decisions: ["The evidence is consistent"],
      risks: [],
    });
  });
});
