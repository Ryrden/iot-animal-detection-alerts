CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ========================
-- Inserts na tabela camera
-- ========================
INSERT INTO camera (id, ip, code) VALUES
(gen_random_uuid(), '192.168.0.101', 'CAM001'),
(gen_random_uuid(), '192.168.0.102', 'CAM002'),
(gen_random_uuid(), '192.168.0.103', 'CAM003');

-- ========================
-- Inserts na tabela image
-- ========================
INSERT INTO image (id, image_url_raw, image_url_processed, description) VALUES
(gen_random_uuid(), 'https://picsum.photos/1280/720', 'https://picsum.photos/1280/720', 'Foto de manhã em floresta'),
(gen_random_uuid(), 'https://picsum.photos/1280/720', 'https://picsum.photos/1280/720', 'Foto à tarde em rio'),
(gen_random_uuid(), 'https://picsum.photos/1280/720', 'https://picsum.photos/1280/720', 'Foto noturna');

-- ========================
-- Inserts na tabela capture
-- ========================
-- Vamos assumir que já pegamos alguns IDs das cameras e imagens acima
-- Substitua os UUIDs pelos que você tiver no seu DB, ou use gen_random_uuid() novamente
INSERT INTO capture (id, camera_id, image_id, captured_at, weather, location) VALUES
(gen_random_uuid(), (SELECT id FROM camera LIMIT 1 OFFSET 0), (SELECT id FROM image LIMIT 1 OFFSET 0), now() - interval '2 hours', 'Sunny', 'Floresta Norte'),
(gen_random_uuid(), (SELECT id FROM camera LIMIT 1 OFFSET 1), (SELECT id FROM image LIMIT 1 OFFSET 1), now() - interval '1 hours', 'Cloudy', 'Rio Sul'),
(gen_random_uuid(), (SELECT id FROM camera LIMIT 1 OFFSET 2), (SELECT id FROM image LIMIT 1 OFFSET 2), now(), 'Rainy', 'Montanha Leste');

-- ========================
-- Inserts na tabela species
-- ========================
INSERT INTO species (label, name) VALUES
('lion', 'Leão'),
('tiger', 'Tigre'),
('bear', 'Urso');

-- ========================
-- Inserts na tabela detection
-- ========================
INSERT INTO detection (id, species_label, capture_id, image_id, confidence, bbox) VALUES
(gen_random_uuid(), 'lion', (SELECT id FROM capture LIMIT 1 OFFSET 0), (SELECT id FROM image LIMIT 1 OFFSET 0), 0.95, '(10,10),(50,50)'),
(gen_random_uuid(), 'tiger', (SELECT id FROM capture LIMIT 1 OFFSET 1), NULL, 0.89, '(15,15),(60,60)'),
(gen_random_uuid(), 'bear', (SELECT id FROM capture LIMIT 1 OFFSET 2), (SELECT id FROM image LIMIT 1 OFFSET 2), 0.76, '(20,20),(70,70)');
