// Mirrors the FastAPI response schemas. Keep field names in sync with the
// backend Pydantic models in src/domains/**/schemas.py.

export interface Manager {
  id: number;
  entry: number;
  league_id: number;
  player_name: string;
  entry_name: string;
  created_at: string;
  updated_at: string;
}

export interface PlayerSummary {
  id: number;
  code: number;
  first_name: string;
  second_name: string;
  web_name: string;
}

export interface ManagerSummary {
  id: number;
  entry: number;
  player_name: string;
  entry_name: string;
}

export interface TransferDetail {
  id: string;
  event: number;
  element_in: PlayerSummary | null;
  element_in_cost: number;
  element_out: PlayerSummary | null;
  element_out_cost: number;
  element_in_points: number | null;
  element_out_points: number | null;
  time: string;
  roi: number | null;
}

export interface ManagerAnalytics {
  manager: ManagerSummary;
  transfers: TransferDetail[];
  best_transfer: TransferDetail | null;
  worst_transfer: TransferDetail | null;
  total_trades: number;
  avg_roi: number | null;
  total_roi: number | null;
  hit_rate: number | null;
  total_transfers: number;
}

export interface EvidenceItem {
  claim: string;
  data_points: string[];
  transfer_ids: string[];
}

export interface TransferAnalyticsSummary {
  narrative: string;
  confidence_score: number;
  evidence: EvidenceItem[];
  managers_analysed: ManagerSummary[];
}

export interface AnalyticsParams {
  entryIds: number[];
  gameWeekStart: number;
  gameWeekEnd: number;
}
