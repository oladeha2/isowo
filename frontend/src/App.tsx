import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "./api";
import type { AnalyticsParams, Manager } from "./types";
import ManagerPicker from "./components/ManagerPicker";
import ComparisonGrid from "./components/ComparisonGrid";
import AiNarrative from "./components/AiNarrative";

export default function App() {
  const [selected, setSelected] = useState<Manager[]>([]);
  const [gwStart, setGwStart] = useState(1);
  const [gwEnd, setGwEnd] = useState(38);
  // Locked-in query: only set when the user commits via "Compare".
  const [committed, setCommitted] = useState<{ params: AnalyticsParams; managers: Manager[] } | null>(
    null,
  );

  const managersQuery = useQuery({ queryKey: ["managers"], queryFn: api.managers });

  const keyBase = committed
    ? [committed.params.entryIds.join(","), committed.params.gameWeekStart, committed.params.gameWeekEnd]
    : [];

  const analyticsQuery = useQuery({
    queryKey: ["analytics", ...keyBase],
    queryFn: () => api.analytics(committed!.params),
    enabled: !!committed,
  });

  const summaryQuery = useQuery({
    queryKey: ["summary", ...keyBase],
    queryFn: () => api.summary(committed!.params),
    enabled: !!committed,
  });

  const toggle = (m: Manager) =>
    setSelected((prev) =>
      prev.some((x) => x.entry === m.entry)
        ? prev.filter((x) => x.entry !== m.entry)
        : prev.length >= 3
          ? prev
          : [...prev, m],
    );

  const remove = (entry: number) =>
    setSelected((prev) => prev.filter((m) => m.entry !== entry));

  const compare = () => {
    if (!selected.length) return;
    setCommitted({
      params: {
        entryIds: selected.map((m) => m.entry),
        gameWeekStart: gwStart,
        gameWeekEnd: gwEnd,
      },
      managers: [...selected],
    });
  };

  const managers = managersQuery.data ?? [];
  const showBoard = !!committed;

  const errText = (e: unknown) => (e instanceof Error ? e.message : "Something went wrong.");

  const analyticsEmpty = useMemo(
    () => analyticsQuery.isSuccess && (analyticsQuery.data?.length ?? 0) === 0,
    [analyticsQuery.isSuccess, analyticsQuery.data],
  );

  return (
    <div className="shell">
      <header className="masthead">
        <div className="brand">
          <div className="brand-mark">i</div>
          <div>
            <div className="brand-name">
              iso<span>wo</span>
            </div>
            <div className="brand-tag">FPL Transfer Lab</div>
          </div>
        </div>
        <p className="masthead-lede">
          Stack mini-league managers side by side on how busy they were in the market — and how
          much those moves actually paid off. Greenlit cells lead each stat.
        </p>
      </header>

      <div className="layout">
        <aside className="sidebar">
          <ManagerPicker
            managers={managers}
            loading={managersQuery.isLoading}
            error={managersQuery.isError ? errText(managersQuery.error) : null}
            selected={selected}
            gwStart={gwStart}
            gwEnd={gwEnd}
            onToggle={toggle}
            onRemove={remove}
            onGwStart={setGwStart}
            onGwEnd={setGwEnd}
            onCompare={compare}
          />
        </aside>

        <main className="main">
          {!showBoard && (
            <section className="panel placeholder-board">
              <h3>Build your line-up to kick off</h3>
              <p>
                Choose between one and three managers in the sidebar, set a gameweek window, then hit{" "}
                <strong>Compare transfers</strong>. The scoreboard and the AI scout report appear
                right here.
              </p>
            </section>
          )}

      {showBoard && (
        <>
          <div className="board-head">
            <h2>The scoreboard</h2>
            <span className="range-pill">
              GW {committed.params.gameWeekStart}–{committed.params.gameWeekEnd}
            </span>
          </div>

          {analyticsQuery.isLoading && (
            <section className="panel state">
              <div className="spinner" />
              <span>Crunching transfer history…</span>
            </section>
          )}

          {analyticsQuery.isError && (
            <section className="panel state error">
              <span className="state-icon">⚠</span>
              <h3>Couldn’t load analytics</h3>
              <span>{errText(analyticsQuery.error)}</span>
            </section>
          )}

          {analyticsEmpty && (
            <section className="panel state">
              <span className="state-icon">∅</span>
              <h3>No transfers in this window</h3>
              <span>None of the selected managers made moves in GW {committed.params.gameWeekStart}–{committed.params.gameWeekEnd}. Try a wider range.</span>
            </section>
          )}

          {analyticsQuery.isSuccess && !analyticsEmpty && (
            <ComparisonGrid
              selected={committed.managers}
              analytics={analyticsQuery.data}
              gwStart={committed.params.gameWeekStart}
              gwEnd={committed.params.gameWeekEnd}
            />
          )}

          <AiNarrative
            loading={summaryQuery.isLoading}
            error={summaryQuery.isError ? errText(summaryQuery.error) : null}
            summary={summaryQuery.data}
          />
        </>
      )}
        </main>
      </div>

      <footer className="footer">
        <span>isowo · Fantasy Premier League transfer insights</span>
        <span>
          Data via the{" "}
          <a href="https://fantasy.premierleague.com/api/" target="_blank" rel="noreferrer">
            FPL API
          </a>
        </span>
      </footer>
    </div>
  );
}
