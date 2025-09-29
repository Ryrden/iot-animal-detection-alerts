import axios from "axios";
import { authService } from "./authService";

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:3333",
  headers: {
    "Content-Type": "application/json",
  },
});

api.interceptors.request.use(async (config) => {
  const credentials = authService.getCredentials();

  if (credentials) {
    const auth = btoa(`${credentials.username}:${credentials.password}`);
    config.headers.Authorization = `Basic ${auth}`;
  }

  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (
      error.response?.status === 401 &&
      !window.location.pathname.includes("/login")
    ) {
      await authService.logout();
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);
