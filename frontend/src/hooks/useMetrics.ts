import { useState, useCallback } from 'react'; 
import { metricsService } from '../services/metricsService';
import { mockDetections, speciesData, timelineData } from '../data/mockData';
import { toast } from '@/lib/toast';

const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true';

interface MetricsSummary {
  totalDetections: number;
  uniqueSpecies: number;
  mostCommonSpecies: string;
  averageConfidence: number;
}

interface SpeciesMetrics {
  species: Array<{
    name: string;
    count: number;
    averageConfidence: number;
  }>;
}

interface HourlyMetrics {
  hours: Array<{
    hour: string;
    detections: number;
  }>;
}

interface UseMetricsReturn {
  summary: MetricsSummary | null;
  speciesMetrics: SpeciesMetrics | null;
  hourlyMetrics: HourlyMetrics | null;
  loading: boolean;
  fetchSummary: (from?: string, to?: string) => Promise<void>;
  fetchSpeciesMetrics: (from?: string, to?: string) => Promise<void>;
  fetchHourlyMetrics: (from?: string, to?: string) => Promise<void>;
}

export function useMetrics(): UseMetricsReturn {
  const [summary, setSummary] = useState<MetricsSummary | null>(null);
  const [speciesMetrics, setSpeciesMetrics] = useState<SpeciesMetrics | null>(null);
  const [hourlyMetrics, setHourlyMetrics] = useState<HourlyMetrics | null>(null);
  const [loading, setLoading] = useState(false);

  const handleError = useCallback((operation: string) => {
    toast.error(operation, {
      description: "Ocorreu um erro inesperado. Por favor, tente novamente mais tarde."
    });
  }, []);

  const fetchSummary = useCallback(async (from?: string, to?: string) => {
    try {
      setLoading(true);

      if (USE_MOCK) {
        // Usar dados já processados do mock
        const totalDetections = speciesData.reduce((sum, species) => sum + species.value, 0);
        const mockSummary: MetricsSummary = {
          totalDetections,
          uniqueSpecies: speciesData.length,
          mostCommonSpecies: speciesData.sort((a, b) => b.value - a.value)[0].name,
          averageConfidence: 0.92 // Valor médio fixo para mock
        };

        // Simular delay da rede
        await new Promise(resolve => setTimeout(resolve, 500));
        setSummary(mockSummary);
      } else {
        const data = await metricsService.getMetricsSummary(from, to);
        setSummary(data);
      }
    } catch (err) {
      handleError('Erro ao carregar métricas dos cartões de resumo');
    } finally {
      setLoading(false);
    }
  }, [handleError]);

  const fetchSpeciesMetrics = useCallback(async (from?: string, to?: string) => {
    try {
      setLoading(true);

      if (USE_MOCK) {
        // Usar os dados do mock de espécies
        const mockSpeciesMetrics: SpeciesMetrics = {
          species: speciesData.map((species) => ({
            name: species.name,
            count: species.value,
            averageConfidence: 0.92 // Média de confiança fixa para dados mockados
          }))
        };

        await new Promise(resolve => setTimeout(resolve, 500));
        setSpeciesMetrics(mockSpeciesMetrics);
      } else {
        const data = await metricsService.getMetricsBySpecies(from, to);
        setSpeciesMetrics(data);
      }
    } catch (err) {
      handleError('Erro ao carregar métricas por espécie');
    } finally {
      setLoading(false);
    }
  }, [handleError]);

  const fetchHourlyMetrics = useCallback(async (from?: string, to?: string) => {
    try {
      setLoading(true);

      if (USE_MOCK) {
        // Usar os dados do mock de timeline
        const mockHourlyMetrics: HourlyMetrics = {
          hours: timelineData.map((timeSlot) => {
            // Converter o formato "HH-HH" para a hora inicial
            const hour = parseInt(timeSlot.hour.split('-')[0]);
            return {
              hour: timeSlot.hour,
              detections: timeSlot.detections
            };
          })
        };

        await new Promise(resolve => setTimeout(resolve, 500));
        setHourlyMetrics(mockHourlyMetrics);
      } else {
        const data = await metricsService.getMetricsByHour(from, to);
        setHourlyMetrics(data);
      }
    } catch (err) {
      handleError('Erro ao carregar métricas por horário');
    } finally {
      setLoading(false);
    }
  }, [handleError]);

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
