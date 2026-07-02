import { useState } from "react";
import { useItems } from "../api/hooks";
import { Badge } from "../components/Badge";

const sgd = (n: number) =>
  n.toLocaleString("en-SG", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export function AllItemsPage() {
  const [search, setSearch] = useState("");
  const { data: items, isLoading } = useItems(search);
  return (
    <>
      <div className="controls">
        <input
          type="search"
          placeholder="Search all line items…"
          aria-label="Search all line items"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>
      <p className="result-count">
        {isLoading ? "Loading…" : `${items?.length ?? 0} line items`}
      </p>
      <div className="ledger-scroll">
        <table className="ledger">
          <thead>
            <tr>
              <th>Stamp</th>
              <th>As invoiced</th>
              <th>Price</th>
              <th>Part no.</th>
              <th>Vehicle</th>
              <th>Source</th>
              <th>Invoice</th>
            </tr>
          </thead>
          <tbody>
            {items?.map((it) => (
              <tr key={it.id}>
                <td><Badge flag={it.exact_flag} /></td>
                <td>{it.description}</td>
                <td className="price">{sgd(it.price)}</td>
                <td className="mono">{it.part_no ?? "—"}</td>
                <td className="mono">{it.vehicle ?? "—"}</td>
                <td className="mono">{it.source}</td>
                <td className="mono">{it.invoice ?? "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
