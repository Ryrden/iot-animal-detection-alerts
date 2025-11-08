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

// Objeto detectado individual (pode ter múltiplos por captura)
export interface DetectedObject {
  id: string;
  species: string;
  confidence: number; // 0..1
  bbox: number[];
}

// Tipo para lista (histórico) - dados essenciais apenas
export interface DetectionSummary {
  id: string;
  capture_id: string;
  timestamp: string; // ISO-8601 UTC
  image?: string;
  camera?: string;
  location?: string;
  detections: DetectedObject[];
}

// Tipo para detalhes completos (modal/página de detalhes)
export interface DetectionDetails {
  id: string;
  capture_id: string;
  timestamp: string; // ISO-8601 UTC
  image?: string;
  camera?: string;
  location?: string;
  detections: DetectedObject[];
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
