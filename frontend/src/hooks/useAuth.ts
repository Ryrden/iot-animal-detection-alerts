import { useContext } from "react";
import { AuthContext } from "../contexts/AuthContext";
import { authService } from "../services/authService";

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }

  const formatTimeRemaining = () => {
    const remaining = authService.getSessionTimeRemaining();
    const hours = Math.floor(remaining / (1000 * 60 * 60));
    const minutes = Math.floor((remaining % (1000 * 60 * 60)) / (1000 * 60));

    return `${hours}h ${minutes}m`;
  };

  return {
    ...context,
    formatTimeRemaining,
  };
}
