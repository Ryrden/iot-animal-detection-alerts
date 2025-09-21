import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, PieChart, Pie, Cell } from "recharts";
import { DetectionChartSkeleton } from "@/components/skeletons";
import { ErrorState } from "@/components/ErrorState";

interface DetectionChartProps {
  type: "species" | "timeline";
  data: any[];
  loading?: boolean;
  error?: string | null;
  onRetry?: () => void;
}

const SPECIES_COLORS = [
  "hsl(var(--forest))",
  "hsl(var(--nature))", 
  "hsl(var(--earth))",
  "hsl(var(--water))",
  "hsl(var(--accent))",
  "hsl(var(--primary))"
];

export function DetectionChart({ type, data, loading = false, error = null, onRetry }: DetectionChartProps) {
  if (loading) {
    return <DetectionChartSkeleton type={type} />;
  }

  if (error) {
    return (
      <Card className={type === "species" ? "col-span-1" : "col-span-2"}>
        <CardHeader>
          <CardTitle>
            {type === "species" ? "Detecções por Espécie" : "Detecções por Horário"}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ErrorState
            title="Erro ao Carregar Gráfico"
            message={error}
            onRetry={onRetry}
            type="general"
            className="border-0 bg-transparent"
          />
        </CardContent>
      </Card>
    );
  }

  if (!data || data.length === 0) {
    return (
      <Card className={type === "species" ? "col-span-1" : "col-span-2"}>
        <CardHeader>
          <CardTitle>
            {type === "species" ? "Detecções por Espécie" : "Detecções por Horário"}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ErrorState
            title="Sem Dados Disponíveis"
            message="Não há dados suficientes para exibir este gráfico."
            type="not-found"
            className="border-0 bg-transparent"
          />
        </CardContent>
      </Card>
    );
  }
  if (type === "species") {
    return (
      <Card className="col-span-1">
        <CardHeader>
          <CardTitle>Detecções por Espécie</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={data}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ specie, percent }) => `${specie} - ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="count"
              >
                {data.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={SPECIES_COLORS[index % SPECIES_COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="col-span-2">
      <CardHeader>
        <CardTitle>Detecções por Horário</CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="hour" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="detections" fill="hsl(var(--forest))" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}