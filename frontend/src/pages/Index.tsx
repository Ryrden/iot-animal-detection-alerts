import { useState } from "react";
import { Camera, Eye, Clock, TrendingUp } from "lucide-react";
import { StatCard } from "@/components/StatCard";
import { DetectionChart } from "@/components/DetectionChart";
import { DetectionGrid } from "@/components/DetectionGrid";
import { DetectionModal } from "@/components/DetectionModal";
import { mockDetections, speciesData, timelineData, Detection } from "@/data/mockData";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import wildlifeHero from "@/assets/wildlife-hero.jpg";

const Index = () => {
  const [selectedDetection, setSelectedDetection] = useState<Detection | null>(null);
  const [modalOpen, setModalOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedSpecies, setSelectedSpecies] = useState("all");

  const filteredDetections = mockDetections.filter(detection => {
    const matchesSearch = detection.species.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         detection.location.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesSpecies = selectedSpecies === "all" || detection.species === selectedSpecies;
    return matchesSearch && matchesSpecies;
  });

  const handleDetectionClick = (detection: Detection) => {
    setSelectedDetection(detection);
    setModalOpen(true);
  };

  const totalDetections = mockDetections.length;
  const uniqueSpecies = new Set(mockDetections.map(d => d.species)).size;
  const todayDetections = mockDetections.filter(d => 
    new Date(d.timestamp).toDateString() === new Date().toDateString()
  ).length;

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
            value={totalDetections}
            icon={Camera}
            trend="+12% esta semana"
            variant="forest"
          />
          <StatCard 
            title="Espécies Identificadas"
            value={uniqueSpecies}
            icon={Eye}
            trend="5 espécies ativas"
            variant="nature"
          />
          <StatCard 
            title="Detecções Hoje"
            value={todayDetections}
            icon={Clock}
            trend="Últimas 24h"
            variant="water"
          />
          <StatCard 
            title="Taxa de Sucesso"
            value="92%"
            icon={TrendingUp}
            trend="Confiança média"
            variant="earth"
          />
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <DetectionChart type="species" data={speciesData} />
          <DetectionChart type="timeline" data={timelineData} />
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
                  <SelectItem value="Onça-pintada">Onça-pintada</SelectItem>
                  <SelectItem value="Capivara">Capivara</SelectItem>
                  <SelectItem value="Tucano">Tucano</SelectItem>
                  <SelectItem value="Tamanduá-bandeira">Tamanduá-bandeira</SelectItem>
                </SelectContent>
              </Select>
              <Button variant="outline">
                Exportar Dados
              </Button>
            </div>

            <DetectionGrid 
              detections={filteredDetections}
              onDetectionClick={handleDetectionClick}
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
