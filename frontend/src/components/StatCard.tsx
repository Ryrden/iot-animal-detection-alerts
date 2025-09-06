import { Card, CardContent } from "@/components/ui/card";
import { LucideIcon } from "lucide-react";

interface StatCardProps {
  title: string;
  value: string | number;
  icon: LucideIcon;
  trend?: string;
  variant?: "forest" | "nature" | "earth" | "water";
}

export function StatCard({ title, value, icon: Icon, trend, variant = "forest" }: StatCardProps) {
  const variants = {
    forest: "bg-forest-light border-forest/20 shadow-nature",
    nature: "bg-nature-light border-nature/20",
    earth: "bg-earth-light border-earth/20", 
    water: "bg-water-light border-water/20"
  };

  const iconVariants = {
    forest: "text-forest",
    nature: "text-nature",
    earth: "text-earth",
    water: "text-water"
  };

  return (
    <Card className={`transition-all duration-300 hover:scale-105 ${variants[variant]}`}>
      <CardContent className="p-6">
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-muted-foreground">{title}</p>
            <p className="text-2xl font-bold">{value}</p>
            {trend && (
              <p className="text-xs text-muted-foreground mt-1">{trend}</p>
            )}
          </div>
          <Icon className={`h-8 w-8 ${iconVariants[variant]}`} />
        </div>
      </CardContent>
    </Card>
  );
}