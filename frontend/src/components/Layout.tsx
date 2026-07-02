import { NavLink, Outlet } from "react-router-dom";
import { useStats } from "../api/hooks";
import { setToken } from "../api/client";

const sgd = (n: number) =>
  n.toLocaleString("en-SG", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export function Layout({ onLogout }: { onLogout: () => void }) {
  const { data: stats } = useStats();
  return (
    <>
      <header className="masthead">
        <div className="wrap masthead-row">
          <div className="brand"><b>Parts Price Ledger</b> · collision repair price benchmark</div>
          <button
            className="logout"
            onClick={() => {
              setToken(null);
              onLogout();
            }}
          >
            Sign out
          </button>
        </div>
      </header>
      <main className="wrap">
        <section className="hero">
          <div className="hero-grid">
            <div>
              <h1>What should<br />that part<span>*</span> cost?</h1>
              <p className="lede">
                A market-rate check built from real Singapore collision-repair invoices.
                Search any part, see the median price of comparable line items pulled from
                other jobs, and spot the ones quoted well off that line.
              </p>
              <p className="fine">
                *prices are per line item as invoiced, in SGD, before GST — grouped
                automatically by description
              </p>
            </div>
            <div className="stamp-corner">
              <div className="stamp">
                Market Rate<br />Check<br /><small>live · recomputed on every upload</small>
              </div>
            </div>
          </div>
          <div className="totals">
            <div className="totals-row">
              <div className="totals-cell">
                <div className="totals-num">{stats?.total_items ?? "—"}</div>
                <div className="totals-label">Line items scanned</div>
              </div>
              <div className="totals-cell">
                <div className="totals-num">{stats?.total_groups ?? "—"}</div>
                <div className="totals-label">Part groups found</div>
              </div>
              <div className="totals-cell">
                <div className="totals-num">{stats?.comparable_groups ?? "—"}</div>
                <div className="totals-label">Groups with 2+ prices</div>
              </div>
              <div className="totals-cell">
                <div className="totals-num">
                  {stats?.overall_median != null ? sgd(stats.overall_median) : "—"}
                </div>
                <div className="totals-label">Median line-item price</div>
              </div>
            </div>
          </div>
        </section>
        <nav className="tabbar">
          <NavLink to="/" end className={({ isActive }) => `tab-btn${isActive ? " active" : ""}`}>
            Browse part groups
          </NavLink>
          <NavLink to="/flagged" className={({ isActive }) => `tab-btn${isActive ? " active" : ""}`}>
            Flagged above market
          </NavLink>
          <NavLink to="/items" className={({ isActive }) => `tab-btn${isActive ? " active" : ""}`}>
            All line items
          </NavLink>
          <NavLink to="/upload" className={({ isActive }) => `tab-btn${isActive ? " active" : ""}`}>
            Upload invoices
          </NavLink>
        </nav>
        <div className="tab-panel active">
          <Outlet />
        </div>
      </main>
    </>
  );
}
