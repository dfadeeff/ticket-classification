// Pure helpers for the priority board (kept separate so they're easy to test).

export const BUCKETS = [
  { key: "P0", label: "Critical" },
  { key: "P1", label: "High" },
  { key: "P2", label: "Medium" },
  { key: "P3", label: "Low" },
];

// Group classified tickets into ordered P0..P3 buckets.
export function groupByPriority(tickets) {
  return BUCKETS.map((b) => ({
    ...b,
    tickets: tickets.filter((t) => t.priority === b.key),
  }));
}

// Compact list of signal phrases worth showing on a card.
export function signalChips(signals = {}) {
  const chips = [];
  if (signals.revenue_impact) chips.push(signals.revenue_impact);
  if (signals.customers_affected) chips.push(signals.customers_affected);
  if (signals.outage) chips.push("outage");
  if (signals.escalation) chips.push("escalated");
  if (signals.deadline) chips.push("deadline");
  if (signals.regression) chips.push("regression");
  return chips;
}