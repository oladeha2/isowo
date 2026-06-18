import type { Manager, ManagerAnalytics } from "../types";
import {
  columnAccent,
  formatAvg,
  formatHitRate,
  formatRoi,
  initials,
  transferLabel,
} from "../utils";

interface Props {
  selected: Manager[];
  analytics: ManagerAnalytics[];
  gwStart: number;
  gwEnd: number;
}

interface CellData {
  value: number | null; // numeric basis for leader comparison
  display: string;
  sub?: string;
  negative?: boolean;
}

interface Row {
  key: string;
  label: string;
  hint: string;
  cell: (a: ManagerAnalytics | undefined) => CellData;
}

const EMPTY: CellData = { value: null, display: "—" };

const ROWS: Row[] = [
  {
    key: "transfers",
    label: "Transfers made",
    hint: "Total moves in the range",
    cell: (a) => (a ? { value: a.total_transfers, display: String(a.total_transfers) } : EMPTY),
  },
  {
    key: "total_roi",
    label: "Total ROI",
    hint: "Net points gained vs players sold",
    cell: (a) =>
      a
        ? { value: a.total_roi, display: formatRoi(a.total_roi), negative: (a.total_roi ?? 0) < 0 }
        : EMPTY,
  },
  {
    key: "avg_roi",
    label: "Avg ROI / move",
    hint: "Mean net points per scored move",
    cell: (a) =>
      a
        ? { value: a.avg_roi, display: formatAvg(a.avg_roi), negative: (a.avg_roi ?? 0) < 0 }
        : EMPTY,
  },
  {
    key: "hit_rate",
    label: "Hit rate",
    hint: "Share of moves that gained points",
    cell: (a) => (a ? { value: a.hit_rate, display: formatHitRate(a.hit_rate) } : EMPTY),
  },
  {
    key: "best",
    label: "Best transfer",
    hint: "Biggest single-move ROI",
    cell: (a) =>
      a?.best_transfer
        ? {
            value: a.best_transfer.roi,
            display: formatRoi(a.best_transfer.roi),
            sub: transferLabel(a.best_transfer),
          }
        : EMPTY,
  },
  {
    key: "worst",
    label: "Worst transfer",
    hint: "Least damaging move leads",
    cell: (a) =>
      a?.worst_transfer
        ? {
            value: a.worst_transfer.roi,
            display: formatRoi(a.worst_transfer.roi),
            sub: transferLabel(a.worst_transfer),
            negative: (a.worst_transfer.roi ?? 0) < 0,
          }
        : EMPTY,
  },
];

export default function ComparisonGrid({ selected, analytics, gwStart, gwEnd }: Props) {
  const byEntry = new Map(analytics.map((a) => [a.manager.entry, a]));
  const columns = selected.map((m) => byEntry.get(m.entry));
  const columnsWithData = columns.filter(Boolean).length;
  const leadersEnabled = columnsWithData >= 2;

  const gridTemplate = `minmax(150px, 0.9fr) repeat(${selected.length}, minmax(0, 1fr))`;

  function leaderSet(row: Row): Set<number> {
    if (!leadersEnabled) return new Set();
    const values = columns.map((a) => row.cell(a).value);
    const present = values.filter((v): v is number => v !== null);
    if (present.length < 2) return new Set();
    const max = Math.max(...present);
    const leaders = new Set<number>();
    values.forEach((v, i) => {
      if (v !== null && v === max) leaders.add(i);
    });
    return leaders;
  }

  return (
    <section className="scoreboard panel">
      <div className="board-grid" style={{ gridTemplateColumns: gridTemplate }}>
        {/* header row */}
        <div className="col-head corner">
          <span className="corner-title">Transfer scoreboard</span>
          <span className="corner-sub">GW {gwStart}–{gwEnd}</span>
        </div>
        {selected.map((m, i) => {
          const hasData = !!columns[i];
          return (
            <div className="col-head col-cell" key={m.entry}>
              <div className="badge-row">
                <span
                  className="avatar"
                  style={{ background: columnAccent(i), color: "var(--bg-900)" }}
                >
                  {initials(m.player_name)}
                </span>
                <div>
                  <div className="name">{m.player_name}</div>
                  <div className="team">{m.entry_name}</div>
                </div>
              </div>
              <span className="entry">
                {hasData ? `Entry #${m.entry}` : "No transfers in range"}
              </span>
            </div>
          );
        })}

        {/* stat rows */}
        {ROWS.map((row) => {
          const leaders = leaderSet(row);
          return (
            <RowFragment
              key={row.key}
              row={row}
              columns={columns}
              leaders={leaders}
            />
          );
        })}
      </div>
    </section>
  );
}

function RowFragment({
  row,
  columns,
  leaders,
}: {
  row: Row;
  columns: (ManagerAnalytics | undefined)[];
  leaders: Set<number>;
}) {
  return (
    <>
      <div className="board-cell stat-label">
        <span className="label">{row.label}</span>
        <span className="hint">{row.hint}</span>
      </div>
      {columns.map((a, i) => {
        const data = row.cell(a);
        const isLeader = leaders.has(i);
        return (
          <div className="board-cell col-cell" key={i}>
            <div className={`stat-value${isLeader ? " leader" : ""}`}>
              {isLeader && <span className="leader-tag">LEADER</span>}
              <span className={`num${data.negative ? " neg" : ""}`}>{data.display}</span>
              {data.sub && <span className="sub players">{data.sub}</span>}
            </div>
          </div>
        );
      })}
    </>
  );
}
