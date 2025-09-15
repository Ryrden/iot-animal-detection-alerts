import { toast } from "@/lib/toast";
import { detectionService } from "@/services/detectionService";
import type { Detection, DetectionListResponse } from "@/services/types";
import { useCallback, useEffect, useState } from "react";

import { mockDetectionResponse, mockDetections } from "@/data/mockData";

const USE_MOCK = import.meta.env.VITE_USE_MOCK === "true";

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
  fetchDetections: (params?: FetchParams) => Promise<void>;
  fetchDetectionById: (id: string) => Promise<void>;
}

export function useDetections(): UseDetectionsReturn {
  const [detections, setDetections] = useState<DetectionListResponse | null>(
    null
  );
  const [currentDetection, setCurrentDetection] = useState<Detection | null>(
    null
  );
  const [loading, setLoading] = useState(false);

  const handleError = useCallback((operation: string) => {
    toast.error(operation, {
      description:
        "Ocorreu um erro inesperado. Por favor, tente novamente mais tarde.",
    });
  }, []);

  const fetchDetections = useCallback(
    async (params?: FetchParams) => {
      try {
        setLoading(true);

        if (USE_MOCK) {
          setDetections(mockDetectionResponse);
          return;
        }

        const data = await detectionService.getDetections(params);
        setDetections(data);
      } catch {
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

        if (USE_MOCK) {
          const detection = mockDetections.find((d) => d.id === id);
          if (!detection) throw new Error("NotFound");
          setCurrentDetection(detection);
          return;
        }

        const data = await detectionService.getDetectionById(id);
        setCurrentDetection(data);
      } catch {
        handleError("Erro ao carregar a detecção");
      } finally {
        setLoading(false);
      }
    },
    [handleError]
  );

  useEffect(() => {
    fetchDetections({
      page: 1,
      limit: 10,
      species: "all",
    });
  }, [fetchDetections]);

  return {
    detections,
    currentDetection,
    loading,
    fetchDetections,
    fetchDetectionById,
  };
}
