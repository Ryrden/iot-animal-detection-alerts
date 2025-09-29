import anteaterImage from "@/assets/anteater-1.jpg";
import capybaraImage from "@/assets/capybara-1.jpg";
import jaguarImage from "@/assets/jaguar-1.jpg";
import toucanImage from "@/assets/toucan-1.jpg";
import {
  DetectionDetails,
  DetectionSummary,
  DetectionListResponse,
  HourlyMetric,
  MetricsSummary,
  SpeciesMetric,
} from "@/services/types";

export const mockDetections: DetectionDetails[] = [
  {
    id: "1",
    species: "Onça-pintada",
    timestamp: "2024-01-19T06:30:00Z",
    image: jaguarImage,
    camera: "CAM-001",
    weather: { temperature: 24, condition: "Parcialmente nublado" },
    location: "Trilha Norte",
    confidence: 0.94,
  },
  {
    id: "2",
    species: "Capivara",
    timestamp: "2024-01-19T15:45:00Z",
    image: capybaraImage,
    camera: "CAM-003",
    weather: { temperature: 28, condition: "Ensolarado" },
    location: "Margem do Rio",
    confidence: 0.89,
  },
  {
    id: "3",
    species: "Tucano",
    timestamp: "2024-01-19T08:15:00Z",
    image: toucanImage,
    camera: "CAM-002",
    weather: { temperature: 22, condition: "Nublado" },
    location: "Dossel Florestal",
    confidence: 0.96,
  },
  {
    id: "4",
    species: "Tamanduá-bandeira",
    timestamp: "2024-01-18T19:20:00Z",
    image: anteaterImage,
    camera: "CAM-004",
    location: "Campo Aberto",
    confidence: 0.87,
  },
];

export const mockDetectionsSummary: DetectionSummary[] = [
  {
    id: "1",
    species: "Onça-pintada",
    timestamp: "2024-01-19T06:30:00Z",
    image: jaguarImage,
    camera: "CAM-001",
    location: "Trilha Norte",
    confidence: 0.94,
  },
  {
    id: "2",
    species: "Capivara",
    timestamp: "2024-01-19T15:45:00Z",
    image: capybaraImage,
    camera: "CAM-003",
    location: "Margem do Rio",
    confidence: 0.89,
  },
  {
    id: "3",
    species: "Tucano",
    timestamp: "2024-01-19T08:15:00Z",
    image: toucanImage,
    camera: "CAM-002",
    location: "Dossel Florestal",
    confidence: 0.96,
  },
  {
    id: "4",
    species: "Tamanduá-bandeira",
    timestamp: "2024-01-18T19:20:00Z",
    image: anteaterImage,
    camera: "CAM-004",
    location: "Campo Aberto",
    confidence: 0.87,
  },
];

export const mockMetricsSummary: MetricsSummary = {
  totalDetections: 68,
  uniqueIdentifiedSpecies: mockDetections.length,
  todayTotalDetections: 2,
  averageConfidence: 0.93,
};

export const mockDetectionResponse: DetectionListResponse = {
  items: mockDetectionsSummary,
  total: mockDetectionsSummary.length,
  page: 1,
  totalPages: 1,
};

export const mockSpeciesMetrics: SpeciesMetric[] = [
  { specie: "Onça-pintada", count: 12 },
  { specie: "Capivara", count: 28 },
  { specie: "Tucano", count: 15 },
  { specie: "Tamanduá", count: 8 },
  { specie: "Preguiça", count: 5 },
];

export const mockHourlyMetrics: HourlyMetric[] = [
  { hour: "00-03", detections: 8 },
  { hour: "03-06", detections: 15 },
  { hour: "06-09", detections: 25 },
  { hour: "09-12", detections: 18 },
  { hour: "12-15", detections: 22 },
  { hour: "15-18", detections: 30 },
  { hour: "18-21", detections: 28 },
  { hour: "21-00", detections: 12 },
];
