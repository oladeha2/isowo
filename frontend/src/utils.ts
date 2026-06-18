import type { TransferDetail } from "./types";

export function initials(name: string): string {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0]?.toUpperCase() ?? "")
    .join("");
}

export function formatRoi(value: number | null): string {
  if (value === null || value === undefined) return "—";
  return value > 0 ? `+${value}` : `${value}`;
}

export function formatAvg(value: number | null): string {
  if (value === null || value === undefined) return "—";
  const rounded = Math.round(value * 10) / 10;
  return rounded > 0 ? `+${rounded}` : `${rounded}`;
}

export function formatHitRate(value: number | null): string {
  if (value === null || value === undefined) return "—";
  return `${Math.round(value * 100)}%`;
}

export function transferLabel(t: TransferDetail | null): string {
  if (!t) return "—";
  const inName = t.element_in?.web_name ?? "?";
  const outName = t.element_out?.web_name ?? "?";
  return `${inName} ← ${outName}`;
}

// A deterministic accent colour per manager column so identity stays stable.
const COLUMN_ACCENTS = ["#04F5FF", "#FF2E92", "#FFB800"];
export function columnAccent(index: number): string {
  return COLUMN_ACCENTS[index % COLUMN_ACCENTS.length];
}
