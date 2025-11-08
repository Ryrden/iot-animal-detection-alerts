import { api } from "./api";
import { DetectionDetails, DetectionListResponse } from "./types";

export const detectionService = {
  // Lista otimizada - retorna apenas dados essenciais
  async getDetections(params?: {
    page?: number;
    limit?: number;
    from?: string;
    to?: string;
    species?: string;
    searchTerm?: string;
  }): Promise<DetectionListResponse> {
    const response = await api.get("/detections", {
      params,
    });
    return response.data;
  },

  // Detalhes completos - incluindo clima
  async getDetectionById(id: string): Promise<DetectionDetails> {
    const response = await api.get(`/detections/${id}`);
    return response.data;
  },

  // Lista de espécies disponíveis
  async getSpeciesList(): Promise<string[]> {
    const response = await api.get("/detections/species");
    return response.data;
  },
};
