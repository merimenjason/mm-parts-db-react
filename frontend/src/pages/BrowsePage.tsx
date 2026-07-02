import { useMemo, useState } from "react";
import { useGroups, useStats } from "../api/hooks";
import type { Group } from "../api/types";
import { DetailPanel } from "../components/DetailPanel";
import { GroupCard } from "../components/GroupCard";

export function BrowsePage() {
  const [search, setSearch] = useState("");
  const [vehicle, setVehicle] = useState("");
  const [source, setSource] = useState("");
  const [sort, setSort] = useState("count");
  const [comparableOnly, setComparableOnly] = useState(true);
  const [selected, setSelected] = useState<Group | null>(null);

  const { data: stats } = useStats();
  const { data: groups, isLoading } = useGroups({
    search,
    vehicle,
    source,
    comparableOnly,
    sort,
  });

  const selectedStillVisible = useMemo(
    () => selected && groups?.some((g) => g.group_key === selected.group_key),
    [selected, groups]
  );

  return (
    <>
      <div className="controls">
        <input
          type="search"
          placeholder="Search a part, part no., or vehicle…"
          aria-label="Search parts"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <select aria-label="Filter by vehicle" value={vehicle} onChange={(e) => setVehicle(e.target.value)}>
          <option value="">All vehicles</option>
          {stats?.vehicles.map((v) => (
            <option key={v} value={v}>{v}</option>
          ))}
        </select>
        <select aria-label="Filter by source invoice" value={source} onChange={(e) => setSource(e.target.value)}>
          <option value="">All invoice sources</option>
          {stats?.sources.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
        <select aria-label="Sort groups" value={sort} onChange={(e) => setSort(e.target.value)}>
          <option value="count">Most listings first</option>
          <option value="medianDesc">Highest median price</option>
          <option value="medianAsc">Lowest median price</option>
          <option value="az">A–Z</option>
        </select>
        <label className="checkbox">
          <input
            type="checkbox"
            checked={comparableOnly}
            onChange={(e) => setComparableOnly(e.target.checked)}
          />
          Only comparable groups (2+)
        </label>
      </div>
      <p className="result-count">
        {isLoading ? "Loading…" : `${groups?.length ?? 0} part groups`}
      </p>
      {groups?.length === 0 && !isLoading ? (
        <div className="empty">No part groups match. Clear a filter or upload more invoices.</div>
      ) : (
        <div className="grid">
          {groups?.map((g) => (
            <GroupCard
              key={g.group_key}
              group={g}
              selected={selected?.group_key === g.group_key}
              onSelect={() =>
                setSelected(selected?.group_key === g.group_key ? null : g)
              }
            />
          ))}
        </div>
      )}
      {selected && selectedStillVisible && (
        <DetailPanel group={selected} onClose={() => setSelected(null)} />
      )}
    </>
  );
}
