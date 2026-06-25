import { describe, it, expect } from "vitest";
import { groupByPriority, signalChips, BUCKETS } from "./lib.js";

const sample = [
  { id: "A", priority: "P0" },
  { id: "B", priority: "P2" },
  { id: "C", priority: "P0" },
  { id: "D", priority: "P3" },
];

describe("groupByPriority", () => {
  it("returns the four buckets in P0..P3 order", () => {
    const groups = groupByPriority(sample);
    expect(groups.map((g) => g.key)).toEqual(["P0", "P1", "P2", "P3"]);
  });

  it("places tickets in the right bucket", () => {
    const groups = groupByPriority(sample);
    const byKey = Object.fromEntries(groups.map((g) => [g.key, g.tickets]));
    expect(byKey.P0.map((t) => t.id)).toEqual(["A", "C"]);
    expect(byKey.P1).toEqual([]);
    expect(byKey.P2.map((t) => t.id)).toEqual(["B"]);
    expect(byKey.P3.map((t) => t.id)).toEqual(["D"]);
  });

  it("covers every bucket label", () => {
    expect(BUCKETS).toHaveLength(4);
  });
});

describe("signalChips", () => {
  it("builds chips from truthy signals only", () => {
    expect(
      signalChips({ revenue_impact: "€15k/hour", outage: true, deadline: false })
    ).toEqual(["€15k/hour", "outage"]);
  });

  it("handles missing signals", () => {
    expect(signalChips()).toEqual([]);
  });
});