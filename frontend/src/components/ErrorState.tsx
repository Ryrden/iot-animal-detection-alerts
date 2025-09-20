import { AlertTriangle, RefreshCw, Wifi, WifiOff } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface ErrorStateProps {
  title?: string;
  message?: string;
  onRetry?: () => void;
  type?: "general" | "network" | "not-found" | "server";
  className?: string;
}

export function ErrorState({ 
  title,
  message, 
  onRetry, 
  type = "general",
  className = "" 
}: ErrorStateProps) {
  const getErrorConfig = () => {
    switch (type) {
      case "network":
        return {
          icon: WifiOff,
          defaultTitle: "Problema de Conexão",
          defaultMessage: "Verifique sua conexão com a internet e tente novamente.",
          iconColor: "text-orange-500"
        };
      case "server":
        return {
          icon: AlertTriangle,
          defaultTitle: "Erro do Servidor",
          defaultMessage: "Nossos servidores estão enfrentando problemas. Tente novamente em alguns minutos.",
          iconColor: "text-red-500"
        };
      case "not-found":
        return {
          icon: AlertTriangle,
          defaultTitle: "Dados não Encontrados",
          defaultMessage: "Os dados solicitados não foram encontrados ou não estão disponíveis no momento.",
          iconColor: "text-yellow-500"
        };
      default:
        return {
          icon: AlertTriangle,
          defaultTitle: "Algo deu errado",
          defaultMessage: "Ocorreu um erro inesperado. Por favor, tente novamente.",
          iconColor: "text-red-500"
        };
    }
  };

  const config = getErrorConfig();
  const Icon = config.icon;

  return (
    <Card className={`border-destructive/50 bg-destructive/5 ${className}`}>
      <CardHeader className="text-center">
        <div className="flex justify-center mb-2">
          <Icon className={`h-12 w-12 ${config.iconColor}`} />
        </div>
        <CardTitle className="text-destructive">
          {title || config.defaultTitle}
        </CardTitle>
      </CardHeader>
      <CardContent className="text-center space-y-4">
        <p className="text-sm text-muted-foreground">
          {message || config.defaultMessage}
        </p>
        {onRetry && (
          <Button 
            onClick={onRetry}
            variant="outline"
            size="sm"
            className="flex items-center gap-2"
          >
            <RefreshCw className="h-4 w-4" />
            Tentar novamente
          </Button>
        )}
      </CardContent>
    </Card>
  );
}
