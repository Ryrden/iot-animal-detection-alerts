import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

interface StatCardSkeletonProps {
  variant?: "forest" | "nature" | "earth" | "water";
}

export function StatCardSkeleton({ variant = "forest" }: StatCardSkeletonProps) {
  const variants = {
    forest: "bg-forest-light border-forest/20 shadow-nature",
    nature: "bg-nature-light border-nature/20",
    earth: "bg-earth-light border-earth/20", 
    water: "bg-water-light border-water/20"
  };

  return (
    <Card className={`transition-all duration-300 ${variants[variant]}`}>
      <CardContent className="p-6">
        <div className="flex items-center justify-between">
          <div className="space-y-2 flex-1">
            <Skeleton className="h-4 w-32" />
            <Skeleton className="h-8 w-16" />
            <Skeleton className="h-3 w-24" />
          </div>
          <Skeleton className="h-8 w-8 rounded-md" />
        </div>
      </CardContent>
    </Card>
  );
}
