const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:3333';

export function buildImageUrl(filename: string | null | undefined): string | null {
  if (!filename) {
    return null;
  }
  
  const cleanFilename = filename.startsWith('/') ? filename.slice(1) : filename;
  return `${API_BASE_URL}/images/${cleanFilename}`;
}