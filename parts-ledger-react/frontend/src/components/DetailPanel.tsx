import { useGroupItems } from "../api/hooks";
import type { Group } from "../api/types";
import { Badge } from "./Badge";

const sgd = (n: number) =>
  n.toLocaleString("en-SG", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export function DetailPanel({ group, onClose }: { group: Group; onClose: () => void }) {
  const { data: items, isLoading } = useGroupItems(group.group_key);
  return (
    <section className="detail">
      <div className="detail-head">
        <div>
          <h2>{group.label}</h2>
          <div className="detail-stats">
            <span>listings <b>{group.count}</b></span>
            {group.median != null && <span>median <b>{sgd(group.median)}</b></span>}
            {group.count >= 2 && (
              <span>
                range <b>{sgd(group.min ?? 0)} – {sgd(group.max ?? 0)}</b>
              </span>
            )}
          </div>
        </div>
        <button className="detail-close" onClick={onClose}>Close</button>
      </div>
      <div className="ledger-scroll">
        {isLoading ? (
          <p className="empty">Loading listings…</p>
        ) : (
          <table className="ledger">
            <thead>
              <tr>
                <th>In group</th>
                <th>As invoiced</th>
                <th>Price</th>
                <th>Part no.</th>
                <th>Vehicle</th>
                <th>Source / invoice</th>
                <th>Exact-match check</th>
              </tr>
            </thead>
            <tbody>
              {items?.map((it) => (
                <tr key={it.id}>
                  <td><Badge flag={it.group_flag} mode="group" /></td>
                  <td>{it.description}</td>
                  <td className="price">{sgd(it.price)}</td>
                  <td className="mono">{it.part_no ?? "—"}</td>
                  <td className="mono">{it.vehicle ?? "—"}</td>
                  <td className="mono">{it.source}{it.invoice ? ` · ${it.invoice}` : ""}</td>
                  <td><Badge flag={it.exact_flag} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </section>
  );
}
