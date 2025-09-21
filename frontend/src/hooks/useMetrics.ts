import { toast } from "@/lib/toast";
import { HourlyMetric, MetricsSummary, SpeciesMetric } from "@/services/types";
import { useCallback, useEffect, useState } from "react";
import { metricsService } from "../services/metricsService";
import {
  mockHourlyMetrics,
  mockMetricsSummary,
  mockSpeciesMetrics,
} from "@/data/mockData";

const USE_MOCK = import.meta.env.VITE_FETCH_METRICS_USE_MOCK === "true";

interface UseMetricsReturn {
  summary: MetricsSummary | null;
  speciesMetrics: SpeciesMetric[] | null;
  hourlyMetrics: HourlyMetric[] | null;
  loading: boolean;
  error: string | null;
  fetchSummary: (from?: string, to?: string) => Promise<void>;
  fetchSpeciesMetrics: (from?: string, to?: string) => Promise<void>;
  fetchHourlyMetrics: (from?: string, to?: string) => Promise<void>;
  retry: () => void;
}

const DEFAULT_SUMMARY: MetricsSummary = {
  totalDetections: 0,
  uniqueIdentifiedSpecies: 0,
  todayTotalDetections: 0,
  averageConfidence: 0,
};

export function useMetrics(): UseMetricsReturn {
  const [summary, setSummary] = useState<MetricsSummary | null>(DEFAULT_SUMMARY);
  const [speciesMetrics, setSpeciesMetrics] = useState<SpeciesMetric[] | null>(
    null
  );
  const [hourlyMetrics, setHourlyMetrics] = useState<HourlyMetric[] | null>(
    null
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleError = useCallback((operation: string, errorMessage?: string) => {
    const message = errorMessage || "Ocorreu um erro inesperado. Por favor, tente novamente mais tarde.";
    setError(message);
    toast.error(operation, {
      description: message,
    });
  }, []);

  const fetchSummary = useCallback(
    async (from?: string, to?: string) => {
      try {
        setLoading(true);
        setError(null);

        if (USE_MOCK) {
          await new Promise(resolve => setTimeout(resolve, 1500));
          setSummary(mockMetricsSummary);
          return;
        }

        const data = await metricsService.getMetricsSummary(from, to);
        setSummary(data);
      } catch (err) {
        console.error("Error fetching summary metrics:", err);
        handleError("Erro ao carregar métricas dos cartões de resumo");
      } finally {
        setLoading(false);
      }
    },
    [handleError]
  );

  const fetchSpeciesMetrics = useCallback(
    async (from?: string, to?: string) => {
      try {
        setLoading(true);
        setError(null);

        if (USE_MOCK) {
          setSpeciesMetrics(mockSpeciesMetrics);
          return;
        }

        const data = await metricsService.getMetricsBySpecies(from, to);
        await new Promise(resolve => setTimeout(resolve, 1500));
        setSpeciesMetrics(data);
      } catch (err) {
        console.error("Error fetching species metrics:", err);
        handleError("Erro ao carregar métricas por espécie");
      } finally {
        setLoading(false);
      }
    },
    [handleError]
  );

  const fetchHourlyMetrics = useCallback(
    async (from?: string, to?: string) => {
      try {
        setLoading(true);
        setError(null);

        if (USE_MOCK) {
          await new Promise(resolve => setTimeout(resolve, 1500));
          setHourlyMetrics(mockHourlyMetrics);
          return;
        }

        const data = await metricsService.getMetricsByHour(from, to);
        setHourlyMetrics(data);
      } catch (err) {
        console.error("Error fetching hourly metrics:", err);
        handleError("Erro ao carregar métricas por horário");
      } finally {
        setLoading(false);
      }
    },
    [handleError]
  );

  const retry = useCallback(() => {
    setError(null);
    Promise.all([fetchSummary(), fetchSpeciesMetrics(), fetchHourlyMetrics()]);
  }, [fetchSummary, fetchSpeciesMetrics, fetchHourlyMetrics]);

  useEffect(() => {
    setError(null);
    Promise.all([fetchSummary(), fetchSpeciesMetrics(), fetchHourlyMetrics()]);
  }, [fetchSummary, fetchSpeciesMetrics, fetchHourlyMetrics]);

  return {
    summary,
    speciesMetrics,
    hourlyMetrics,
    loading,
    error,
    fetchSummary,
    fetchSpeciesMetrics,
    fetchHourlyMetrics,
    retry,
  };
}
