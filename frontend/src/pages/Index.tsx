import wildlifeHero from "@/assets/wildlife-hero.jpg";
import { DetectionChart } from "@/components/DetectionChart";
import { DetectionGrid } from "@/components/DetectionGrid";
import { DetectionModal } from "@/components/DetectionModal";
import { StatCard } from "@/components/StatCard";
import { ErrorBoundary } from "@/components/ErrorBoundary";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useDetections } from "@/hooks/useDetections";
import { useMetrics } from "@/hooks/useMetrics";
import { Detection } from "@/services/types";
import { Camera, Clock, Eye, TrendingUp } from "lucide-react";
import { useState } from "react";

const Index = () => {
  const [selectedDetection, setSelectedDetection] = useState<Detection | null>(
    null
  );
  const [modalOpen, setModalOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedSpecies, setSelectedSpecies] = useState("all");
  const [page, setPage] = useState(1);
  const limit = 10;

  const {
    detections,
    loading: detectionsLoading,
    error: detectionsError,
    retry: retryDetections,
  } = useDetections();

  const {
    summary,
    speciesMetrics,
    hourlyMetrics,
    loading: metricsLoading,
    error: metricsError,
    retry: metricsRetry,
  } = useMetrics();

  const handleDetectionClick = (detection: Detection) => {
    setSelectedDetection(detection);
    setModalOpen(true);
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Hero Section */}
      <div className="relative h-64 bg-gradient-to-r from-forest to-nature">
        <img
          src={wildlifeHero}
          alt="Wildlife Monitoring"
          className="w-full h-full object-cover opacity-30"
        />
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="text-center text-white">
            <h1 className="text-4xl font-bold mb-2">
              Sistema de Monitoramento de Fauna
            </h1>
            <p className="text-xl opacity-90">
              Detecção inteligente com ESP32 e IA
            </p>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-8 space-y-8">
        {/* Statistics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <ErrorBoundary>
            <StatCard
              title="Total de Detecções"
              value={summary?.totalDetections || 0}
              icon={Camera}
              trend={`+12% esta semana`}
              variant="forest"
              loading={metricsLoading.summary}
              error={metricsError.summary}
              onRetry={metricsRetry.summary}
            />
          </ErrorBoundary>
          
          <ErrorBoundary>
            <StatCard
              title="Total de Espécies Identificadas"
              value={summary?.uniqueIdentifiedSpecies || 0}
              icon={Eye}
              trend={"0 novas esta semana"}
              variant="nature"
              loading={metricsLoading.summary}
              error={metricsError.summary}
              onRetry={metricsRetry.summary}
            />
          </ErrorBoundary>
          
          <ErrorBoundary>
            <StatCard
              title="Detecções Hoje"
              value={summary?.todayTotalDetections || 0}
              icon={Clock}
              trend="Nas Últimas 24h"
              variant="water"
              loading={metricsLoading.summary}
              error={metricsError.summary}
              onRetry={metricsRetry.summary}
            />
          </ErrorBoundary>
          
          <ErrorBoundary>
            <StatCard
              title="Taxa de Sucesso"
              value={`${(summary?.averageConfidence || 0) * 100}%`}
              icon={TrendingUp}
              trend="De Confiança média"
              variant="earth"
              loading={metricsLoading.summary}
              error={metricsError.summary}
              onRetry={metricsRetry.summary}
            />
          </ErrorBoundary>
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <ErrorBoundary>
            <DetectionChart
              type="species"
              data={speciesMetrics || []}
              loading={metricsLoading.species}
              error={metricsError.species}
              onRetry={metricsRetry.species}
            />
          </ErrorBoundary>
          
          <ErrorBoundary>
            <DetectionChart
              type="timeline"
              data={hourlyMetrics || []}
              loading={metricsLoading.hourly}
              error={metricsError.hourly}
              onRetry={metricsRetry.hourly}
            />
          </ErrorBoundary>
        </div>

        {/* Filters and Search */}
        <Card>
          <CardHeader>
            <CardTitle>Histórico de Detecções</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col md:flex-row gap-4 mb-6">
              <Input
                placeholder="Buscar por espécie ou localização..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="flex-1"
              />
              <Select
                value={selectedSpecies}
                onValueChange={setSelectedSpecies}
              >
                <SelectTrigger className="w-full md:w-48">
                  <SelectValue placeholder="Filtrar por espécie" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Todas as espécies</SelectItem>
                  {speciesMetrics?.map((s) => (
                    <SelectItem key={s.specie} value={s.specie}>
                      {s.specie}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Button variant="outline">Exportar Dados</Button>
            </div>

            <ErrorBoundary>
              <DetectionGrid
                detections={detections?.items ?? []}
                onDetectionClick={handleDetectionClick}
                loading={detectionsLoading}
                error={detectionsError}
                onRetry={retryDetections}
              />
            </ErrorBoundary>
          </CardContent>
        </Card>
      </div>

      <DetectionModal
        detection={selectedDetection}
        open={modalOpen}
        onOpenChange={setModalOpen}
      />
    </div>
  );
};

export default Index;
