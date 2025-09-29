export interface MetricsSummary {
  totalDetections: number;
  uniqueIdentifiedSpecies: number;
  todayTotalDetections: number;
  averageConfidence: number; // 0..1 (UI multiplies by 100)
}
export interface SpeciesMetric {
  specie: string;
  count: number;
}

export interface HourlyMetric {
  hour: string;
  detections: number;
}

// Tipo para lista (histórico) - dados essenciais apenas
export interface DetectionSummary {
  id: string;
  species: string;
  timestamp: string; // ISO-8601 UTC
  image?: string;
  camera?: string;
  location?: string;
  confidence: number; // 0..1
}

// Tipo para detalhes completos (modal/página de detalhes)
export interface DetectionDetails {
  id: string;
  species: string;
  timestamp: string; // ISO-8601 UTC
  image?: string;
  camera?: string;
  location?: string;
  confidence: number; // 0..1
  weather?: { temperature: number; condition: string };
}

// Para compatibilidade - usar DetectionDetails para objetos completos
export type Detection = DetectionDetails;

export interface DetectionListResponse {
  items: DetectionSummary[];
  total: number;
  page: number;
  totalPages: number;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface User {
  username: string;
}

export interface LoginResponse {
  message: string;
  username: string;
}

export interface AuthState {
  user: User | null;
  credentials: LoginRequest | null;
  isAuthenticated: boolean;
}
