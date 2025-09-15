import { toast } from "@/lib/toast";
import { HourlyMetric, MetricsSummary, SpeciesMetric } from "@/services/types";
import { useCallback, useEffect, useState } from "react";
import { metricsService } from "../services/metricsService";
import {
  mockHourlyMetrics,
  mockMetricsSummary,
  mockSpeciesMetrics,
} from "@/data/mockData";

const USE_MOCK = import.meta.env.VITE_USE_MOCK === "true";

interface UseMetricsReturn {
  summary: MetricsSummary | null;
  speciesMetrics: SpeciesMetric[] | null;
  hourlyMetrics: HourlyMetric[] | null;
  loading: boolean;
  fetchSummary: (from?: string, to?: string) => Promise<void>;
  fetchSpeciesMetrics: (from?: string, to?: string) => Promise<void>;
  fetchHourlyMetrics: (from?: string, to?: string) => Promise<void>;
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

  const handleError = useCallback((operation: string) => {
    toast.error(operation, {
      description:
        "Ocorreu um erro inesperado. Por favor, tente novamente mais tarde.",
    });
  }, []);

  const fetchSummary = useCallback(
    async (from?: string, to?: string) => {
      try {
        setLoading(true);

        if (USE_MOCK) {
          setSummary(mockMetricsSummary);
          return;
        }

        const data = await metricsService.getMetricsSummary(from, to);
        setSummary(data);
      } catch {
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

        if (USE_MOCK) {
          setSpeciesMetrics(mockSpeciesMetrics);
          return;
        }

        const data = await metricsService.getMetricsBySpecies(from, to);
        setSpeciesMetrics(data);
      } catch {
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

        if (USE_MOCK) {
          setHourlyMetrics(mockHourlyMetrics);
          return;
        }

        const data = await metricsService.getMetricsByHour(from, to);
        setHourlyMetrics(data);
      } catch {
        handleError("Erro ao carregar métricas por horário");
      } finally {
        setLoading(false);
      }
    },
    [handleError]
  );

  useEffect(() => {
    Promise.all([fetchSummary(), fetchSpeciesMetrics(), fetchHourlyMetrics()]);
  }, [fetchSummary, fetchSpeciesMetrics, fetchHourlyMetrics]);

  return {
    summary,
    speciesMetrics,
    hourlyMetrics,
    loading,
    fetchSummary,
    fetchSpeciesMetrics,
    fetchHourlyMetrics,
  };
}
