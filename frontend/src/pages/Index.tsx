import wildlifeHero from "@/assets/wildlife-hero.jpg";
import { DetectionChart } from "@/components/DetectionChart";
import { DetectionGrid } from "@/components/DetectionGrid";
import { DetectionModal } from "@/components/DetectionModal";
import { StatCard } from "@/components/StatCard";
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
import { useEffect, useState } from "react";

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
  } = useDetections();

  const {
    summary,
    speciesMetrics,
    hourlyMetrics,
    loading: metricsLoading,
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
          <StatCard
            title="Total de Detecções"
            value={summary.totalDetections}
            icon={Camera}
            trend={`+12% esta semana`}
            variant="forest"
            // TODO: (Nice-to-have) Permitir que os componentes tenham um estado de loading
            //loading={metricsLoading}
          />
          <StatCard
            title="Total de Espécies Identificadas"
            value={summary.uniqueIdentifiedSpecies}
            icon={Eye}
            trend={"0 novas esta semana"}
            variant="nature"
            //loading={metricsLoading}
          />
          <StatCard
            title="Detecções Hoje"
            value={summary.todayTotalDetections}
            icon={Clock}
            trend="Nas Últimas 24h"
            variant="water"
            //loading={detectionsLoading}
          />
          <StatCard
            title="Taxa de Sucesso"
            value={`${summary.averageConfidence * 100}%`}
            icon={TrendingUp}
            trend="De Confiança média"
            variant="earth"
            //loading={metricsLoading}
          />
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {speciesMetrics && (
            <DetectionChart
              type="species"
              data={speciesMetrics}
              //loading={metricsLoading}
            />
          )}
          {hourlyMetrics && (
            <DetectionChart
              type="timeline"
              data={hourlyMetrics}
              //loading={metricsLoading}
            />
          )}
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
                    <SelectItem key={s.name} value={s.name}>
                      {s.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Button variant="outline">Exportar Dados</Button>
            </div>

            <DetectionGrid
              detections={detections?.items ?? []}
              onDetectionClick={handleDetectionClick}
              // loading={detectionsLoading}
            />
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
