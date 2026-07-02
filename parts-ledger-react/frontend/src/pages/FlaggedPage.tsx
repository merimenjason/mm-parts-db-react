import { useFlagged } from "../api/hooks";
import { Badge } from "../components/Badge";

const sgd = (n: number) =>
  n.toLocaleString("en-SG", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export function FlaggedPage() {
  const { data: items, isLoading } = useFlagged();
  return (
    <>
      <p className="flag-note">
        Compared strictly against <b>the exact same part description</b> — not just a
        similar part — so this only covers items that have another identical-wording
        listing somewhere else in the ledger to check against. These aren't necessarily
        wrong — a heavier-duty variant or a rush job can cost more — but they're worth
        a second look first.
      </p>
      <p className="result-count">
        {isLoading ? "Loading…" : `${items?.length ?? 0} line items flagged above market`}
      </p>
      {items?.length === 0 && !isLoading ? (
        <div className="empty">Nothing flagged — no exact-match listing sits at 1.5× its median or more.</div>
      ) : (
        <div className="ledger-scroll">
          <table className="ledger">
            <thead>
              <tr>
                <th>Stamp</th>
                <th>As invoiced</th>
                <th>Price</th>
                <th>vs. exact-match median</th>
                <th>Vehicle / source</th>
                <th>Compared against</th>
              </tr>
            </thead>
            <tbody>
              {items?.map((it) => (
                <tr key={it.id}>
                  <td><Badge flag={it.exact_flag} /></td>
                  <td>{it.description}</td>
                  <td className="price">{sgd(it.price)}</td>
                  <td className="mono">
                    {it.exact_median != null
                      ? `${it.exact_ratio}× of ${sgd(it.exact_median)}`
                      : "—"}
                  </td>
                  <td className="mono">
                    {it.vehicle ?? "—"}<br />{it.source}
                  </td>
                  <td className="mono">
                    {it.exact_peers.map((p, i) => (
                      <div key={i}>
                        {sgd(p.price)} · {p.source}{p.vehicle ? ` · ${p.vehicle}` : ""}
                      </div>
                    ))}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
