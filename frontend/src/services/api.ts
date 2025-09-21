import axios from 'axios';

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:3000',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': 'Basic YWRtaW46YWRtaW4=' // TODO: Criar um sistema de autenticação real no front
  },
});
