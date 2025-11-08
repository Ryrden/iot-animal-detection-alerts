-- Adiciona coluna temperature na tabela capture
ALTER TABLE capture ADD COLUMN IF NOT EXISTS temperature FLOAT8;
