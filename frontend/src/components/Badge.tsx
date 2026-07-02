import type { Flag } from "../api/types";

const LABELS: Record<string, Record<Flag, string>> = {
  exact: { high: "Above market", low: "Below market", typical: "At market", none: "No exact match" },
  group: { high: "Pricier in group", low: "Cheaper in group", typical: "Typical in group", none: "—" },
};

export function Badge({ flag, mode = "exact" }: { flag: Flag; mode?: "exact" | "group" }) {
  return <span className={`badge ${flag}`}>{LABELS[mode][flag]}</span>;
}
