import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

interface DetectionChartSkeletonProps {
  type: "species" | "timeline";
}

export function DetectionChartSkeleton({ type }: DetectionChartSkeletonProps) {
  if (type === "species") {
    return (
      <Card className="col-span-1">
        <CardHeader>
          <CardTitle>
            <Skeleton className="h-6 w-40" />
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-center h-[300px]">
            <Skeleton className="h-40 w-40 rounded-full" />
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="col-span-2">
      <CardHeader>
        <CardTitle>
          <Skeleton className="h-6 w-48" />
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-[300px] space-y-4">
          {/* Chart bars skeleton */}
          <div className="flex items-end justify-between h-full space-x-2">
            {Array.from({ length: 12 }).map((_, index) => (
              <div key={index} className="flex flex-col items-center space-y-2 flex-1">
                <Skeleton 
                  className="w-full rounded-t-md" 
                  style={{ height: `${Math.random() * 80 + 20}%` }}
                />
                <Skeleton className="h-3 w-6" />
              </div>
            ))}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
