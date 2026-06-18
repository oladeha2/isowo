import type { TransferAnalyticsSummary } from "../types";

interface Props {
  loading: boolean;
  error: string | null;
  summary: TransferAnalyticsSummary | undefined;
}

export default function AiNarrative({ loading, error, summary }: Props) {
  const confidence = summary ? Math.round(summary.confidence_score * 100) : 0;

  return (
    <section className="scout panel">
      <div className="scout-head">
        <span className="scout-icon" aria-hidden>
          ✦
        </span>
        <div>
          <div className="eyebrow">AI scout report</div>
          <h2>What the numbers are saying</h2>
        </div>
      </div>

      {loading && (
        <div className="scout-loading">
          <div className="spinner" />
          <div className="pulse">
            Reading the transfer ledger…
            <span>The scout is synthesising a narrative across your managers.</span>
          </div>
        </div>
      )}

      {error && !loading && (
        <div className="state error" style={{ padding: "30px 0 6px" }}>
          <span className="state-icon">⚠</span>
          {error}
        </div>
      )}

      {summary && !loading && !error && (
        <>
          <div className="narrative">
            {summary.narrative
              .split(/\n{2,}/)
              .filter((p) => p.trim())
              .map((p, i) => (
                <p key={i}>{p}</p>
              ))}
          </div>

          <div className="confidence">
            <span className="c-label">Confidence</span>
            <div className="conf-track">
              <div className="conf-fill" style={{ width: `${confidence}%` }} />
            </div>
            <span className="conf-pct tnum">{confidence}%</span>
          </div>

          {summary.evidence.length > 0 && (
            <div className="evidence">
              <div className="eyebrow">Evidence chain</div>
              {summary.evidence.map((e, i) => (
                <div className="evidence-item" key={i}>
                  <div className="claim">{e.claim}</div>
                  {e.data_points.length > 0 && (
                    <ul className="evidence-points">
                      {e.data_points.map((d, j) => (
                        <li key={j}>{d}</li>
                      ))}
                    </ul>
                  )}
                  {e.transfer_ids.length > 0 && (
                    <div className="evidence-ids">
                      {e.transfer_ids.map((id) => (
                        <span className="id-chip tnum" key={id}>
                          {id}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </section>
  );
}
