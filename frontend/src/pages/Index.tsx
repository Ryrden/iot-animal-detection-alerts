import { useState, useEffect } from "react";
import { Camera, Eye, Clock, TrendingUp } from "lucide-react";
import { StatCard } from "@/components/StatCard";
import { DetectionChart } from "@/components/DetectionChart";
import { DetectionGrid } from "@/components/DetectionGrid";
import { DetectionModal } from "@/components/DetectionModal";
import { Detection } from "@/data/mockData";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import wildlifeHero from "@/assets/wildlife-hero.jpg";
import { useDetections } from "@/hooks/useDetections";
import { useMetrics } from "@/hooks/useMetrics";

const Index = () => {
  const [selectedDetection, setSelectedDetection] = useState<Detection | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedSpecies, setSelectedSpecies] = useState("all");
  const [page, setPage] = useState(1);
  const limit = 10;

  const { 
    detections, 
    loading: detectionsLoading,
    fetchDetections
  } = useDetections();

  const { 
    summary, 
    speciesMetrics,
    hourlyMetrics,
    loading: metricsLoading,
    fetchSummary,
    fetchSpeciesMetrics,
    fetchHourlyMetrics
  } = useMetrics();

  useEffect(() => {
    Promise.all([
      fetchSummary(),
      fetchSpeciesMetrics(),
      fetchHourlyMetrics()
    ]);
  }, [fetchSummary, fetchSpeciesMetrics, fetchHourlyMetrics]);

  useEffect(() => {
    fetchDetections({
      page,
      limit,
      species: selectedSpecies === "all" ? undefined : selectedSpecies
    });
  }, [fetchDetections, page, selectedSpecies]);

  const handleDetectionClick = (detection: Detection) => {
    setSelectedDetection(detection);
    setModalOpen(true);
  };

  // Valores para os cards de estatísticas
  const totalDetectionsValue = summary?.totalDetections ?? 0;
  const uniqueSpeciesValue = summary?.uniqueSpecies ?? 0;
  const averageConfidence = summary?.averageConfidence ? Math.round(summary.averageConfidence * 100) : 0;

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
            <h1 className="text-4xl font-bold mb-2">Sistema de Monitoramento de Fauna</h1>
            <p className="text-xl opacity-90">Detecção inteligente com ESP32 e IA</p>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-8 space-y-8">
        {/* Statistics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard 
            title="Total de Detecções"
            value={totalDetectionsValue}
            icon={Camera}
            trend={`${detections?.items.length ?? 0} esta semana`}
            variant="forest"
            // TODO: (Nice-to-have) Permitir que os componentes tenham um estado de loading
            //loading={metricsLoading}
          />
          <StatCard 
            title="Espécies Identificadas"
            value={uniqueSpeciesValue}
            icon={Eye}
            trend={summary?.mostCommonSpecies ? `${summary.mostCommonSpecies} espécies ativas` : ""}
            variant="nature"
            //loading={metricsLoading}
          />
          <StatCard 
            title="Detecções Recentes"
            value={detections?.items.length ?? 0}
            icon={Clock}
            trend="Últimas 24h"
            variant="water"
            //loading={detectionsLoading}
          />
          <StatCard 
            title="Taxa de Sucesso"
            value={`${averageConfidence}%`}
            icon={TrendingUp}
            trend="Confiança média"
            variant="earth"
            //loading={metricsLoading}
          />
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {speciesMetrics && (
            <DetectionChart 
              type="species" 
              data={speciesMetrics.species.map(s => ({
                name: s.name,
                value: s.count,
                confidence: s.averageConfidence
              }))}
              //loading={metricsLoading}
            />
          )}
          {hourlyMetrics && (
            <DetectionChart 
              type="timeline" 
              data={hourlyMetrics.hours}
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
              <Select value={selectedSpecies} onValueChange={setSelectedSpecies}>
                <SelectTrigger className="w-full md:w-48">
                  <SelectValue placeholder="Filtrar por espécie" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Todas as espécies</SelectItem>
                  {speciesMetrics?.species.map(s => (
                    <SelectItem key={s.name} value={s.name}>
                      {s.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Button variant="outline">
                Exportar Dados
              </Button>
            </div>

            <DetectionGrid 
              detections={detections?.items ?? []}
              onDetectionClick={handleDetectionClick}
              loading={detectionsLoading}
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
