import { useMemo, useState } from "react";
import type { Manager } from "../types";
import { columnAccent, initials } from "../utils";

const MAX = 3;

interface Props {
  managers: Manager[];
  loading: boolean;
  error: string | null;
  selected: Manager[];
  gwStart: number;
  gwEnd: number;
  onToggle: (m: Manager) => void;
  onRemove: (entry: number) => void;
  onGwStart: (v: number) => void;
  onGwEnd: (v: number) => void;
  onCompare: () => void;
}

export default function ManagerPicker(props: Props) {
  const { managers, loading, error, selected, gwStart, gwEnd } = props;
  const [search, setSearch] = useState("");

  const selectedEntries = useMemo(
    () => new Set(selected.map((m) => m.entry)),
    [selected],
  );

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return managers;
    return managers.filter(
      (m) =>
        m.player_name.toLowerCase().includes(q) ||
        m.entry_name.toLowerCase().includes(q),
    );
  }, [managers, search]);

  const atLimit = selected.length >= MAX;
  const validGw = gwStart >= 1 && gwEnd <= 38 && gwStart <= gwEnd;
  const canCompare = selected.length >= 1 && validGw;

  return (
    <section className="picker panel">
      <div className="controls-head">
        <h2>Pick your managers</h2>
        <span className="pick-count">
          <b>{selected.length}</b> / {MAX} selected
        </span>
      </div>

      <input
          className="search"
          placeholder="Search by manager or team name…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          aria-label="Search managers"
        />

        <div className="manager-scroll">
          {loading && <div className="state">Loading managers…</div>}
          {error && (
            <div className="state error">
              <span className="state-icon">⚠</span>
              {error}
            </div>
          )}
          {!loading && !error && filtered.length === 0 && (
            <div className="state">No managers match “{search}”.</div>
          )}

          {!loading &&
            !error &&
            filtered.map((m) => {
              const isSel = selectedEntries.has(m.entry);
              const disabled = !isSel && atLimit;
              return (
                <button
                  key={m.entry}
                  className={`manager-row${isSel ? " selected" : ""}${
                    disabled ? " disabled" : ""
                  }`}
                  onClick={() => !disabled && props.onToggle(m)}
                  disabled={disabled}
                  aria-pressed={isSel}
                >
                  <span
                    className="avatar"
                    style={{
                      background: isSel
                        ? "var(--green)"
                        : "linear-gradient(140deg,#5a2a6b,#3a1146)",
                      color: isSel ? "var(--pl-purple)" : "var(--lilac)",
                    }}
                  >
                    {initials(m.player_name)}
                  </span>
                  <span className="manager-meta">
                    <div className="name">{m.player_name}</div>
                    <div className="team">{m.entry_name}</div>
                  </span>
                  <span className="tick">{isSel ? "✓" : ""}</span>
                </button>
              );
            })}
        </div>

        <div className="lineup-section">
          <div className="eyebrow" style={{ marginBottom: 10 }}>
            Line-up
          </div>
          <div className="lineup">
            {Array.from({ length: MAX }).map((_, i) => {
              const m = selected[i];
              if (!m) {
                return (
                  <div className="lineup-slot" key={`empty-${i}`}>
                    <span
                      className="avatar"
                      style={{ background: "rgba(255,255,255,0.05)", color: "var(--lilac-dim)" }}
                    >
                      {i + 1}
                    </span>
                    <span className="empty-label">Empty slot</span>
                  </div>
                );
              }
              return (
                <div className="lineup-slot filled" key={m.entry}>
                  <span
                    className="avatar"
                    style={{ background: columnAccent(i), color: "var(--bg-900)" }}
                  >
                    {initials(m.player_name)}
                  </span>
                  <span className="manager-meta">
                    <div className="name">{m.player_name}</div>
                    <div className="team">{m.entry_name}</div>
                  </span>
                  <button
                    className="slot-remove"
                    onClick={() => props.onRemove(m.entry)}
                    aria-label={`Remove ${m.player_name}`}
                  >
                    ×
                  </button>
                </div>
              );
            })}
          </div>
        </div>

        <div className="gw">
          <div className="eyebrow">Gameweek range</div>
          <div className="gw-inputs">
            <div className="gw-field">
              <label htmlFor="gw-start">From</label>
              <input
                id="gw-start"
                className="tnum"
                type="number"
                min={1}
                max={38}
                value={gwStart}
                onChange={(e) => props.onGwStart(Number(e.target.value))}
              />
            </div>
            <span className="gw-dash">→</span>
            <div className="gw-field">
              <label htmlFor="gw-end">To</label>
              <input
                id="gw-end"
                className="tnum"
                type="number"
                min={1}
                max={38}
                value={gwEnd}
                onChange={(e) => props.onGwEnd(Number(e.target.value))}
              />
            </div>
          </div>
        </div>

        <button className="compare-btn" onClick={props.onCompare} disabled={!canCompare}>
          Compare transfers
        </button>
    </section>
  );
}
