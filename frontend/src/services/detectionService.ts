import { api } from "./api";
import { Detection, DetectionListResponse } from "./types";

export const detectionService = {
  async getDetections(params?: {
    page?: number;
    limit?: number;
    from?: string;
    to?: string;
    species?: string;
  }): Promise<DetectionListResponse> {
    const response = await api.get("/detections", {
      params,
    });
    return response.data;
  },

  async getDetectionById(id: string): Promise<Detection> {
    const response = await api.get(`/detections/${id}`);
    return response.data;
  },
};
