import { toast } from "@/lib/toast";
import { detectionService } from "@/services/detectionService";
import type { DetectionDetails, DetectionListResponse } from "@/services/types";
import { useCallback, useEffect, useState } from "react";

import { mockDetectionResponse, mockDetections } from "@/data/mockData";

const USE_MOCK = import.meta.env.VITE_FETCH_DETECTIONS_USE_MOCK === "true";

type DetectionParams = {
  page?: number;
  limit?: number;
  species?: string;
  searchTerm?: string;
  from?: string;
  to?: string;
};

interface UseDetectionsReturn {
  detections: DetectionListResponse | null;
  currentDetection: DetectionDetails | null;
  speciesList: string[];
  loading: boolean;
  loadingDetails: boolean;
  loadingSpecies: boolean;
  error: string | null;
  fetchDetections: (params?: DetectionParams) => Promise<void>;
  fetchDetectionById: (id: string) => Promise<void>;
  fetchSpeciesList: () => Promise<void>;
  retry: () => void;
  refetch: () => void;
}

export function useDetections(): UseDetectionsReturn {
  const [detections, setDetections] = useState<DetectionListResponse | null>(
    null
  );
  const [currentDetection, setCurrentDetection] = useState<DetectionDetails | null>(
    null
  );
  const [speciesList, setSpeciesList] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [loadingDetails, setLoadingDetails] = useState(false);
  const [loadingSpecies, setLoadingSpecies] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleError = useCallback((operation: string, errorMessage?: string) => {
    const message = errorMessage || "Ocorreu um erro inesperado. Por favor, tente novamente mais tarde.";
    setError(message);
    toast.error(operation, {
      description: message,
    });
  }, []);

  const fetchDetections = useCallback(
    async (params?: DetectionParams) => {
      try {
        setLoading(true);
        setError(null);

        if (USE_MOCK) {
          await new Promise(resolve => setTimeout(resolve, 1500));
          setDetections(mockDetectionResponse);
          return;
        }

        const data = await detectionService.getDetections(params || {});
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
        setLoadingDetails(true);
        setError(null);

        if (USE_MOCK) {
          const detection = mockDetections.find((d) => d.id === id);
          if (!detection) throw new Error("NotFound");
          await new Promise(resolve => setTimeout(resolve, 1500));
          setCurrentDetection(detection);
          return;
        }

        const data = await detectionService.getDetectionById(id);
        setCurrentDetection(data);
      } catch (err) {
        console.error("Error fetching detection by id:", err);
        handleError("Erro ao carregar a detecção");
      } finally {
        setLoadingDetails(false);
      }
    },
    [handleError]
  );

  const fetchSpeciesList = useCallback(
    async () => {
      try {
        setLoadingSpecies(true);
        
        if (USE_MOCK) {
          await new Promise(resolve => setTimeout(resolve, 500));
          setSpeciesList(["cat", "dog", "bird"]);
          return;
        }

        const data = await detectionService.getSpeciesList();
        setSpeciesList(data);
      } catch (err) {
        console.error("Error fetching species list:", err);
        // Não mostra toast de erro para lista de espécies (não é crítico)
      } finally {
        setLoadingSpecies(false);
      }
    },
    []
  );

  const retry = useCallback(() => {
    fetchDetections({ page: 1, limit: 10 });
  }, [fetchDetections]);

  const refetch = useCallback(() => {
    fetchDetections();
  }, [fetchDetections]);

  return {
    detections,
    currentDetection,
    speciesList,
    loading,
    loadingDetails,
    loadingSpecies,
    error,
    fetchDetections,
    fetchDetectionById,
    fetchSpeciesList,
    retry,
    refetch,
  };
}
