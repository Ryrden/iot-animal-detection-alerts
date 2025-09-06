import { api } from './api';
import { Detection } from '../data/mockData';

export interface DetectionListResponse {
  items: Detection[];
  total: number;
  page: number;
  totalPages: number;
}

export const detectionService = {
  async getDetections(params?: {
    page?: number;
    limit?: number;
    from?: string;
    to?: string;
    species?: string;
  }): Promise<DetectionListResponse> {
    const response = await api.get('/detections', {
      params
    });
    return response.data;
  },

  async getDetectionById(id: string): Promise<Detection> {
    const response = await api.get(`/detections/${id}`);
    return response.data;
  },
};
