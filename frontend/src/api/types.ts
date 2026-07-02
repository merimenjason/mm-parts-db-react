export interface Stats {
  total_items: number;
  total_groups: number;
  comparable_groups: number;
  overall_median: number | null;
  exact_comparable_groups: number;
  exact_high_flags: number;
  exact_low_flags: number;
  vehicles: string[];
  sources: string[];
}

export interface Group {
  group_key: string;
  label: string;
  count: number;
  median: number | null;
  min: number | null;
  max: number | null;
  prices: number[];
}

export interface Peer {
  price: number;
  source: string;
  invoice: string | null;
  vehicle: string | null;
}

export type Flag = "high" | "low" | "typical" | "none";

export interface Item {
  id: number;
  description: string;
  part_no: string | null;
  price: number;
  source: string;
  supplier: string | null;
  invoice: string | null;
  date: string | null;
  vehicle: string | null;
  chassis: string | null;
  group_key: string;
  exact_key: string;
  group_median: number | null;
  group_ratio: number | null;
  group_flag: Flag;
  exact_count: number;
  exact_median: number | null;
  exact_ratio: number | null;
  exact_flag: Flag;
  exact_peers: Peer[];
}

export interface IngestRow {
  description: string;
  part_no: string | null;
  price: number;
}

export interface IngestJob {
  id: number;
  filename: string;
  status: "uploaded" | "parsed" | "confirmed" | "failed";
  error: string | null;
  header: Record<string, string> | null;
  rows: IngestRow[] | null;
  created_at: string;
}
