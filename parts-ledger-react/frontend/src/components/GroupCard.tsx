import type { Group } from "../api/types";
import { DotPlot } from "./DotPlot";

const sgd = (n: number) =>
  n.toLocaleString("en-SG", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export function GroupCard({
  group,
  selected,
  onSelect,
}: {
  group: Group;
  selected: boolean;
  onSelect: () => void;
}) {
  return (
    <button className={`gcard${selected ? " selected" : ""}`} onClick={onSelect}>
      <div className="gcard-top">
        <span className="gcard-label">{group.label}</span>
        <span className="gcard-n">{group.count}×</span>
      </div>
      {group.median != null && (
        <div className="gcard-median">
          <span className="num">{sgd(group.median)}</span>
          <span className="cur">SGD median</span>
        </div>
      )}
      {group.count >= 2 ? (
        <>
          <div className="gcard-range">
            range {sgd(group.min ?? 0)} – {sgd(group.max ?? 0)}
          </div>
          <div className="gcard-dots">
            <DotPlot prices={group.prices} median={group.median} />
          </div>
        </>
      ) : (
        <div className="gcard-single">single listing — no comparison available</div>
      )}
    </button>
  );
}
