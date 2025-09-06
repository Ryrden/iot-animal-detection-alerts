import { useState, useCallback } from 'react';
import { detectionService } from '../services/detectionService';
import { Detection, mockDetections } from '../data/mockData';
import { toast } from '@/lib/toast';

const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true';

interface DetectionListResponse {
  items: Detection[];
  total: number;
  page: number;
  totalPages: number;
}

interface UseDetectionsReturn {
  detections: DetectionListResponse | null;
  currentDetection: Detection | null;
  loading: boolean;
  fetchDetections: (params?: {
    page?: number;
    limit?: number;
    from?: string;
    to?: string;
    species?: string;
  }) => Promise<void>;
  fetchDetectionById: (id: string) => Promise<void>;
}

export function useDetections(): UseDetectionsReturn {
  const [detections, setDetections] = useState<DetectionListResponse | null>(null);
  const [currentDetection, setCurrentDetection] = useState<Detection | null>(null);
  const [loading, setLoading] = useState(false);

  const handleError = useCallback((operation: string) => {
    toast.error(operation, {
      description: "Ocorreu um erro inesperado. Por favor, tente novamente mais tarde."
    });
  }, []);

  const fetchDetections = useCallback(async (params?: {
    page?: number;
    limit?: number;
    from?: string;
    to?: string;
    species?: string;
  }) => {
    try {
      setLoading(true);

      if (USE_MOCK) {
        // Simular paginação com os dados mockados
        const page = params?.page || 1;
        const limit = params?.limit || 10;
        const start = (page - 1) * limit;
        const end = start + limit;
        const filteredData = params?.species
          ? mockDetections.filter(d => d.species === params.species)
          : mockDetections;

        const mockResponse: DetectionListResponse = {
          items: filteredData.slice(start, end),
          total: filteredData.length,
          page,
          totalPages: Math.ceil(filteredData.length / limit)
        };

        // Simular delay da rede
        await new Promise(resolve => setTimeout(resolve, 500));
        setDetections(mockResponse);
      } else {
        const data = await detectionService.getDetections(params);
        setDetections(data);
      }
    } catch (err) {
      handleError('Erro ao carregar a lista de detecções');
    } finally {
      setLoading(false);
    }
  }, [handleError]);

  const fetchDetectionById = useCallback(async (id: string) => {
    try {
      setLoading(true);

      if (USE_MOCK) {
        // Simular delay da rede
        await new Promise(resolve => setTimeout(resolve, 500));
        const detection = mockDetections.find(d => d.id === id);
        if (detection) {
          setCurrentDetection(detection);
        } else {
          throw new Error('Detection not found');
        }
      } else {
        const data = await detectionService.getDetectionById(id);
        setCurrentDetection(data);
      }
    } catch (err) {
      handleError('Erro ao carregar a detecção');
    } finally {
      setLoading(false);
    }
  }, [handleError]);

  return {
    detections,
    currentDetection,
    loading,
    fetchDetections,
    fetchDetectionById,
  };
}
