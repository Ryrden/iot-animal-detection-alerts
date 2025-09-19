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


class Detection(BaseModel):
    id: str
    species: Optional[str]
    timestamp: str
    image: str
    camera: Optional[str]
    weather: Optional[Dict]  # ou WeatherInfo
    location: Optional[str]
    confidence: float


class DetectionListResponse(BaseModel):
    items: List[Detection]
    total: int
    page: int
    totalPages: int
