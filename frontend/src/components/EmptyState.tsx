import { Database, FileSearch, BarChart3 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { AlertCircle } from "lucide-react";

interface EmptyStateProps {
  title: string;
  message: string;
  icon?: "default" | "database" | "search" | "chart";
  onRetry?: () => void;
  className?: string;
}

const icons = {
  default: AlertCircle,
  database: Database,
  search: FileSearch,
  chart: BarChart3,
};

export function EmptyState({
  title,
  message,
  icon = "default",
  onRetry,
  className = "",
}: EmptyStateProps) {
  const Icon = icons[icon];

  return (
    <div className={`flex flex-col items-center justify-center p-8 text-center ${className}`}>
      <div className="rounded-full bg-muted p-3 mb-4">
        <Icon className="h-6 w-6 text-muted-foreground" />
      </div>
      <h3 className="text-lg font-semibold text-foreground mb-2">{title}</h3>
      <p className="text-sm text-muted-foreground mb-4 max-w-sm">{message}</p>
      {onRetry && (
        <Button
          variant="outline"
          size="sm"
          onClick={onRetry}
          className="gap-2"
        >
          Atualizar
        </Button>
      )}
    </div>
  );
}
