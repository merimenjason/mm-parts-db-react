import { useQuery } from "@tanstack/react-query";
import { api } from "./client";
import type { Group, IngestJob, Item, Stats } from "./types";

export const useStats = () =>
  useQuery({ queryKey: ["stats"], queryFn: () => api<Stats>("/api/stats") });

export function useGroups(params: {
  search: string;
  vehicle: string;
  source: string;
  comparableOnly: boolean;
  sort: string;
}) {
  const qs = new URLSearchParams({
    search: params.search,
    vehicle: params.vehicle,
    source: params.source,
    comparable_only: String(params.comparableOnly),
    sort: params.sort,
  });
  return useQuery({
    queryKey: ["groups", params],
    queryFn: () => api<Group[]>(`/api/groups?${qs}`),
  });
}

export const useGroupItems = (groupKey: string | null) =>
  useQuery({
    queryKey: ["groupItems", groupKey],
    queryFn: () =>
      api<Item[]>(`/api/groups/${encodeURIComponent(groupKey!)}/items`),
    enabled: groupKey !== null,
  });

export const useItems = (search: string) =>
  useQuery({
    queryKey: ["items", search],
    queryFn: () => api<Item[]>(`/api/items?search=${encodeURIComponent(search)}`),
  });

export const useFlagged = () =>
  useQuery({
    queryKey: ["flagged"],
    queryFn: () => api<Item[]>("/api/items/flagged?direction=high"),
  });

export const useIngestJobs = () =>
  useQuery({
    queryKey: ["ingestJobs"],
    queryFn: () => api<IngestJob[]>("/api/ingest/jobs"),
  });
