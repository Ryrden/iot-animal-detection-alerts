from pydantic import BaseModel
from typing import List, Optional, Dict


# ========== AUTH ==========
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ========== METRICS ==========
class MetricsSummary(BaseModel):
    totalDetections: int
    uniqueIdentifiedSpecies: int
    todayTotalDetections: int
    averageConfidence: float


class SpeciesMetric(BaseModel):
    name: str
    count: int


class HourlyMetric(BaseModel):
    hour: str
    detections: int


# ========== DETECTIONS ==========
class WeatherInfo(BaseModel):
    temperature: Optional[float]
    condition: Optional[str]

# Schema para uma detecção individual (objeto detectado)
class DetectedObject(BaseModel):
    id: str
    species: str
    confidence: float
    bbox: Optional[str] = None

# Schema para lista (histórico) - agrupado por Capture
class DetectionSummary(BaseModel):
    id: str  # Para compatibilidade com frontend
    capture_id: str
    timestamp: str
    image: Optional[str]
    camera: Optional[str]
    location: Optional[str]
    detections: List[DetectedObject]  # Lista de objetos detectados nesta captura

# Schema para detalhes completos (modal/página de detalhes)
class DetectionDetails(BaseModel):
    id: str  # Para compatibilidade com frontend
    capture_id: str
    timestamp: str
    image: Optional[str]
    camera: Optional[str]
    weather: Optional[dict]
    location: Optional[str]
    detections: List[DetectedObject]  # Lista de objetos detectados nesta captura

class DetectionListResponse(BaseModel):
    items: List[DetectionSummary]
    total: int
    page: int
    totalPages: int
