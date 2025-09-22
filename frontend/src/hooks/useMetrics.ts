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
  loading: {
    summary: boolean;
    species: boolean;
    hourly: boolean;
  };
  error: {
    summary: string | null;
    species: string | null;
    hourly: string | null;
  };
  fetchSummary: (from?: string, to?: string) => Promise<void>;
  fetchSpeciesMetrics: (from?: string, to?: string) => Promise<void>;
  fetchHourlyMetrics: (from?: string, to?: string) => Promise<void>;
  retry: {
    summary: () => void;
    species: () => void;
    hourly: () => void;
    all: () => void;
  };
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
  
  const [loading, setLoading] = useState({
    summary: false,
    species: false,
    hourly: false,
  });
  
  const [error, setError] = useState({
    summary: null as string | null,
    species: null as string | null,
    hourly: null as string | null,
  });

  const handleError = useCallback((type: keyof typeof error, operation: string, errorMessage?: string) => {
    const message = errorMessage || "Ocorreu um erro inesperado. Por favor, tente novamente mais tarde.";
    setError(prev => ({ ...prev, [type]: message }));
    toast.error(operation, {
      description: message,
    });
  }, []);

  const fetchSummary = useCallback(
    async (from?: string, to?: string) => {
      try {
        setLoading(prev => ({ ...prev, summary: true }));
        setError(prev => ({ ...prev, summary: null }));

        if (USE_MOCK) {
          await new Promise(resolve => setTimeout(resolve, 1500));
          setSummary(mockMetricsSummary);
          return;
        }

        const data = await metricsService.getMetricsSummary(from, to);
        setSummary(data);
      } catch (err) {
        console.error("Error fetching summary metrics:", err);
        handleError("summary", "Erro ao carregar métricas dos cartões de resumo");
      } finally {
        setLoading(prev => ({ ...prev, summary: false }));
      }
    },
    [handleError]
  );

  const fetchSpeciesMetrics = useCallback(
    async (from?: string, to?: string) => {
      try {
        setLoading(prev => ({ ...prev, species: true }));
        setError(prev => ({ ...prev, species: null }));

        if (USE_MOCK) {
          await new Promise(resolve => setTimeout(resolve, 1500));
          setSpeciesMetrics(mockSpeciesMetrics);
          return;
        }

        const data = await metricsService.getMetricsBySpecies(from, to);
        setSpeciesMetrics(data);
      } catch (err) {
        console.error("Error fetching species metrics:", err);
        handleError("species", "Erro ao carregar métricas por espécie");
      } finally {
        setLoading(prev => ({ ...prev, species: false }));
      }
    },
    [handleError]
  );

  const fetchHourlyMetrics = useCallback(
    async (from?: string, to?: string) => {
      try {
        setLoading(prev => ({ ...prev, hourly: true }));
        setError(prev => ({ ...prev, hourly: null }));

        if (USE_MOCK) {
          await new Promise(resolve => setTimeout(resolve, 1500));
          setHourlyMetrics(mockHourlyMetrics);
          return;
        }

        const data = await metricsService.getMetricsByHour(from, to);
        setHourlyMetrics(data);
      } catch (err) {
        console.error("Error fetching hourly metrics:", err);
        handleError("hourly", "Erro ao carregar métricas por horário");
      } finally {
        setLoading(prev => ({ ...prev, hourly: false }));
      }
    },
    [handleError]
  );

  const retry = {
    summary: useCallback(() => {
      fetchSummary();
    }, [fetchSummary]),
    
    species: useCallback(() => {
      fetchSpeciesMetrics();
    }, [fetchSpeciesMetrics]),
    
    hourly: useCallback(() => {
      fetchHourlyMetrics();
    }, [fetchHourlyMetrics]),
    
    all: useCallback(() => {
      Promise.all([fetchSummary(), fetchSpeciesMetrics(), fetchHourlyMetrics()]);
    }, [fetchSummary, fetchSpeciesMetrics, fetchHourlyMetrics])
  };

  useEffect(() => {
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
