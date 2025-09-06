import { api } from './api';

export interface MetricsSummary {
  // TODO: Adicionar contrato da API
}

export interface SpeciesMetrics {
  // TODO: Adicionar contrato da API
}

export interface HourlyMetrics {
  // TODO: Adicionar contrato da API
}

export const metricsService = {
  async getMetricsSummary(from?: string, to?: string) {
    const response = await api.get('/metrics/summary', {
      params: { from, to }
    });
    return response.data;
  },

  async getMetricsBySpecies(from?: string, to?: string) {
    const response = await api.get('/metrics/by-species', {
      params: { from, to }
    });
    return response.data;
  },

  async getMetricsByHour(from?: string, to?: string) {
    const response = await api.get('/metrics/by-hour', {
      params: { from, to }
    });
    return response.data;
  },
};
