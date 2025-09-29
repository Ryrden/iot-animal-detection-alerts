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

export interface Detection {
  id: string;
  species: string;
  timestamp: string; // ISO-8601 UTC
  image: string;
  camera: string;
  location: string;
  confidence: number; // 0..1
  weather?: { temperature: number; condition: string };
}

export interface DetectionListResponse {
  items: Detection[];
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
