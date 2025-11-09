-- Migration 005: Add camera streaming fields
-- Adiciona campos para suporte a streaming e status de câmeras

ALTER TABLE camera 
ADD COLUMN IF NOT EXISTS last_seen TIMESTAMPTZ,
ADD COLUMN IF NOT EXISTS status BOOLEAN DEFAULT TRUE,
ADD COLUMN IF NOT EXISTS stream_url VARCHAR(512);

-- Atualiza last_seen para câmeras existentes
UPDATE camera 
SET last_seen = NOW() 
WHERE last_seen IS NULL;

-- Adiciona índice para consultas por status
CREATE INDEX IF NOT EXISTS idx_camera_status ON camera(status);
CREATE INDEX IF NOT EXISTS idx_camera_last_seen ON camera(last_seen);

-- Comentários
COMMENT ON COLUMN camera.last_seen IS 'Timestamp do último heartbeat recebido da câmera';
COMMENT ON COLUMN camera.status IS 'Status da câmera: TRUE = online, FALSE = offline';
COMMENT ON COLUMN camera.stream_url IS 'URL do stream RTSP/HTTP da câmera (opcional)';
