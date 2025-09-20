import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

interface DetectionGridSkeletonProps {
  count?: number;
}

export function DetectionGridSkeleton({ count = 8 }: DetectionGridSkeletonProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
      {Array.from({ length: count }).map((_, index) => (
        <Card key={index} className="transition-all duration-300">
          <CardContent className="p-4">
            <div className="space-y-3">
              {/* Image skeleton */}
              <Skeleton className="w-full h-40 rounded-lg" />

              <div className="space-y-2">
                {/* Badges skeleton */}
                <div className="flex items-center justify-between">
                  <Skeleton className="h-5 w-16 rounded-full" />
                  <Skeleton className="h-5 w-12 rounded-full" />
                </div>

                {/* Date and time skeleton */}
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <Skeleton className="h-3 w-3" />
                    <Skeleton className="h-4 w-20" />
                  </div>
                  <div className="flex items-center gap-2">
                    <Skeleton className="h-3 w-3" />
                    <Skeleton className="h-4 w-16" />
                  </div>
                </div>

                {/* Location skeleton */}
                <Skeleton className="h-3 w-32" />
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
