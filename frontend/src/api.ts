import type {
  AnalyticsParams,
  Manager,
  ManagerAnalytics,
  TransferAnalyticsSummary,
} from "./types";

// Same-origin: nginx (prod) / vite proxy (dev) forwards these to the API.
const BASE = "";

async function getJSON<T>(url: string): Promise<T> {
  const res = await fetch(url, { headers: { Accept: "application/json" } });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body?.detail ?? detail;
    } catch {
      /* keep statusText */
    }
    throw new Error(typeof detail === "string" ? detail : `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

function analyticsQuery({ entryIds, gameWeekStart, gameWeekEnd }: AnalyticsParams): string {
  const params = new URLSearchParams();
  for (const id of entryIds) params.append("entry_ids", String(id));
  params.set("game_week_start", String(gameWeekStart));
  params.set("game_week_end", String(gameWeekEnd));
  return params.toString();
}

export const api = {
  managers: () => getJSON<Manager[]>(`${BASE}/v1/managers/`),

  analytics: (p: AnalyticsParams) =>
    getJSON<ManagerAnalytics[]>(`${BASE}/v1/transfers/analytics?${analyticsQuery(p)}`),

  summary: (p: AnalyticsParams) =>
    getJSON<TransferAnalyticsSummary>(
      `${BASE}/v1/transfers/analytics/summary?${analyticsQuery(p)}`,
    ),
};
