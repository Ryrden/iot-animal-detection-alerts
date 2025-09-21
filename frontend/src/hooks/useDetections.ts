import { toast } from "@/lib/toast";
import { detectionService } from "@/services/detectionService";
import type { Detection, DetectionListResponse } from "@/services/types";
import { useCallback, useEffect, useState } from "react";

import { mockDetectionResponse, mockDetections } from "@/data/mockData";


type FetchParams = {
  page?: number;
  limit?: number;
  from?: string;
  to?: string;
  species?: string;
};

interface UseDetectionsReturn {
  detections: DetectionListResponse | null;
  currentDetection: Detection | null;
  loading: boolean;
  error: string | null;
  fetchDetections: (params?: FetchParams) => Promise<void>;
  fetchDetectionById: (id: string) => Promise<void>;
  retry: () => void;
}

export function useDetections(): UseDetectionsReturn {
  const [detections, setDetections] = useState<DetectionListResponse | null>(
    null
  );
  const [currentDetection, setCurrentDetection] = useState<Detection | null>(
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

  const fetchDetections = useCallback(
    async (params?: FetchParams) => {
      try {
        setLoading(true);
        setError(null);

        const data = await detectionService.getDetections(params);
        setDetections(data);
      } catch (err) {
        console.error("Error fetching detections:", err);
        handleError("Erro ao carregar a lista de detecções");
      } finally {
        setLoading(false);
      }
    },
    [handleError]
  );

  const fetchDetectionById = useCallback(
    async (id: string) => {
      try {
        setLoading(true);
        setError(null);

        const data = await detectionService.getDetectionById(id);
        setCurrentDetection(data);
      } catch (err) {
        console.error("Error fetching detection by id:", err);
        handleError("Erro ao carregar a detecção");
      } finally {
        setLoading(false);
      }
    },
    [handleError]
  );

  const retry = useCallback(() => {
    setError(null);
    fetchDetections({
      page: 1,
      limit: 10
    });
  }, [fetchDetections]);

  useEffect(() => {
    fetchDetections({
      page: 1,
      limit: 10
    });
  }, [fetchDetections]);

  return {
    detections,
    currentDetection,
    loading,
    error,
    fetchDetections,
    fetchDetectionById,
    retry,
  };
}
