import React, { createContext, useContext, useState, useEffect, ReactNode, useCallback } from 'react';
import { authService } from '../services/authService';
import { User, LoginRequest } from '../services/types';
import { toast } from '@/lib/toast';

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (credentials: LoginRequest) => Promise<void>;
  logout: () => Promise<void>;
  extendSession: () => void;
}

export const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // Session management with warnings
  const checkSession = useCallback(() => {
    if (!authService.isAuthenticated() && user) {
      toast.error('Your session has expired. Please log in again.');
      setUser(null);
    }
  }, [user]);

  useEffect(() => {
    const initAuth = () => {
      const savedUser = authService.getUser();
      
      if (savedUser && authService.isAuthenticated()) {
        setUser(savedUser);
      } else {
        authService.logout();
        setUser(null);
      }
      setIsLoading(false);
    };

    initAuth();

    const sessionCheckInterval = setInterval(checkSession, 5 * 60 * 1000); // 5 minutes
    
    checkSession();

    return () => {
      clearInterval(sessionCheckInterval);
    };
  }, [checkSession, user]);

  const login = async (credentials: LoginRequest) => {
    await authService.login(credentials);
    const savedUser = authService.getUser();
    setUser(savedUser);
  };

  const logout = async () => {
    await authService.logout();
    setUser(null);
  };

  const extendSession = () => {
    authService.extendSession();
    toast.success('Session extended for another 24 hours.');
  };

  return (
    <AuthContext.Provider value={{
      user,
      isAuthenticated: !!user,
      isLoading,
      login,
      logout,
      extendSession
    }}>
      {children}
    </AuthContext.Provider>
  );
}

