import { api } from "./api";
import { HourlyMetric, MetricsSummary, SpeciesMetric } from "./types";

export const metricsService = {
  async getMetricsSummary(from?: string, to?: string): Promise<MetricsSummary> {
    const response = await api.get("/metrics/summary", {
      params: { from, to },
    });
    return response.data;
  },

  async getMetricsBySpecies(
    from?: string,
    to?: string
  ): Promise<SpeciesMetric[]> {
    const response = await api.get("/metrics/by-species", {
      params: { from, to },
    });
    return response.data;
  },

  async getMetricsByHour(from?: string, to?: string): Promise<HourlyMetric[]> {
    const response = await api.get("/metrics/by-hour", {
      params: { from, to },
    });
    return response.data;
  },
};
