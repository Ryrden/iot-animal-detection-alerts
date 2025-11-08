import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Badge } from "@/components/ui/badge";
import {
  Calendar,
  Clock,
  Camera,
  Thermometer,
  Cloud,
  MapPin,
} from "lucide-react";
import { DetectionDetails } from "@/services/types";
import { DetectionModalSkeleton } from "@/components/skeletons";
import { buildImageUrl } from "@/lib/imageUtils";

interface DetectionModalProps {
  detection: DetectionDetails | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  loading?: boolean;
}

export function DetectionModal({
  detection,
  open,
  onOpenChange,
  loading = false,
}: DetectionModalProps) {

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            {loading || !detection ? (
              <>
                <div className="w-32 h-6 bg-gray-200 rounded animate-pulse" />
                <div className="w-20 h-6 bg-gray-200 rounded animate-pulse" />
              </>
            ) : (
              <>
                Detecção{detection.detections.length > 1 ? 's' : ''} de{' '}
                {detection.detections.map((d) => d.species).join(', ')}
                <div className="flex gap-1">
                  {detection.detections.map((d, idx) => (
                    <Badge key={idx} variant="secondary">
                      {(d.confidence * 100).toFixed(1)}%
                    </Badge>
                  ))}
                </div>
              </>
            )}
          </DialogTitle>
        </DialogHeader>

        {loading || !detection ? (
          <DetectionModalSkeleton />
        ) : (
          (() => {
            const date = new Date(detection.timestamp);
            return (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-4">
                  <img
                    src={buildImageUrl(detection.image) || '/placeholder.svg'}
                    alt={`Detecção de ${detection.detections.map(d => d.species).join(', ')}`}
                    className="w-full rounded-lg shadow-card"
                  />
                </div>

                <div className="space-y-6">
                  <div className="space-y-4">
                    <h3 className="text-lg font-semibold text-forest">
                      Informações da Detecção
                    </h3>

                    <div className="space-y-3">
                      <div className="flex items-center gap-3">
                        <Calendar className="h-4 w-4 text-muted-foreground" />
                        <span className="text-sm">
                          {date.toLocaleDateString("pt-BR")}
                        </span>
                      </div>

                      <div className="flex items-center gap-3">
                        <Clock className="h-4 w-4 text-muted-foreground" />
                        <span className="text-sm">
                          {date.toLocaleTimeString("pt-BR")}
                        </span>
                      </div>

                      <div className="flex items-center gap-3">
                        <Camera className="h-4 w-4 text-muted-foreground" />
                        <span className="text-sm">{detection.camera}</span>
                      </div>

                      <div className="flex items-center gap-3">
                        <MapPin className="h-4 w-4 text-muted-foreground" />
                        <span className="text-sm">{detection.location}</span>
                      </div>
                    </div>
                  </div>

                  {detection.weather && (
                    <div className="space-y-4">
                      <h3 className="text-lg font-semibold text-water">
                        Condições Ambientais
                      </h3>
                      <div className="space-y-3">
                        <div className="flex items-center gap-3">
                          <Thermometer className="h-4 w-4 text-muted-foreground" />
                          <span className="text-sm">
                            {detection.weather.temperature}°C
                          </span>
                        </div>

                        <div className="flex items-center gap-3">
                          <Cloud className="h-4 w-4 text-muted-foreground" />
                          <span className="text-sm">
                            {detection.weather.condition}
                          </span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            );
          })()
        )}
      </DialogContent>
    </Dialog>
  );
}
