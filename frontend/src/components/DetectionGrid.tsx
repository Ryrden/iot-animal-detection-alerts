import { ErrorState } from "@/components/ErrorState";
import { EmptyState } from "@/components/EmptyState";
import { DetectionGridSkeleton } from "@/components/skeletons";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { DetectionSummary } from "@/services/types";
import { buildImageUrl } from "@/lib/imageUtils";
import { Calendar, Clock } from "lucide-react";

interface DetectionGridProps {
  detections: DetectionSummary[];
  onDetectionClick: (detection: DetectionSummary) => void;
  loading?: boolean;
  error?: string | null;
  onRetry?: () => void;
}

export function DetectionGrid({
  detections,
  onDetectionClick,
  loading = false,
  error = null,
  onRetry,
}: DetectionGridProps) {
  if (loading) {
    return <DetectionGridSkeleton count={4} />;
  }

  if (error) {
    return (
      <ErrorState
        title="Erro ao Carregar Detecções"
        message={error}
        onRetry={onRetry}
        type="general"
      />
    );
  }

  if (!detections.length) {
    return (
      <EmptyState
        title="Nenhuma detecção encontrada"
        message="Não há detecções disponíveis para os filtros selecionados. Tente ajustar os critérios de busca."
        icon="search"
      />
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
      {detections.map((detection) => {
        const date = new Date(detection.timestamp);

        return (
          <Card
            key={detection.id}
            className="cursor-pointer transition-all duration-300 hover:scale-105 hover:shadow-elevated"
            onClick={() => onDetectionClick(detection)}
          >
            <CardContent className="p-4">
              <div className="space-y-3">
                <img
                  src={buildImageUrl(detection.image) || '/placeholder.svg'}
                  alt={`Detecção de ${detection.detections.map(d => d.species).join(', ')}`}
                  className="w-full h-40 object-cover rounded-lg"
                />

                <div className="space-y-2">
                  <div className="flex items-center justify-between flex-wrap gap-1">
                    <div className="flex gap-1 flex-wrap">
                      {detection.detections.map((d, idx) => (
                        <Badge key={idx} className="bg-forest text-white">
                          {d.species}
                        </Badge>
                      ))}
                    </div>
                    <div className="flex gap-1">
                      {detection.detections.map((d, idx) => (
                        <Badge key={idx} variant="outline">
                          {(d.confidence * 100).toFixed(0)}%
                        </Badge>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-1">
                    <div className="flex items-center gap-2 text-sm text-muted-foreground">
                      <Calendar className="h-3 w-3" />
                      {date.toLocaleDateString("pt-BR")}
                    </div>

                    <div className="flex items-center gap-2 text-sm text-muted-foreground">
                      <Clock className="h-3 w-3" />
                      {date.toLocaleTimeString("pt-BR", {
                        hour: "2-digit",
                        minute: "2-digit",
                      })}
                    </div>
                  </div>

                  <p className="text-xs text-muted-foreground">
                    {detection.camera} • {detection.location}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}
