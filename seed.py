#!/usr/bin/env python3

import os
import sys
import uuid
from datetime import datetime, timedelta
import io
from typing import List

import psycopg2
from psycopg2.extras import RealDictCursor
import bcrypt
from minio import Minio
from PIL import Image, ImageDraw, ImageFont
from dotenv import load_dotenv
import random

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "postgres"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres")
}

MINIO_CONFIG = {
    "endpoint": os.getenv("MINIO_ENDPOINT", "localhost:5373"),
    "access_key": os.getenv("MINIO_ROOT_USER", "minioadmin"),
    "secret_key": os.getenv("MINIO_ROOT_PASSWORD", "minioadmin123"),
    "bucket": os.getenv("MINIO_BUCKET", "detections"),
    "secure": False
}

def print_config_debug():
    print("🔧 Configurações carregadas:")
    print(f"   Diretório atual: {os.getcwd()}")
    print(f"   DB_HOST: {DB_CONFIG['host']}")
    print(f"   DB_PORT: {DB_CONFIG['port']}")
    print(f"   MINIO_ENDPOINT: {MINIO_CONFIG['endpoint']}")
    print(f"   MINIO_ROOT_USER: {MINIO_CONFIG['access_key']}")
    print(f"   MINIO_ROOT_PASSWORD: {'*' * len(MINIO_CONFIG['secret_key']) if MINIO_CONFIG['secret_key'] else 'NÃO DEFINIDA'}")
    print(f"   MINIO_BUCKET: {MINIO_CONFIG['bucket']}")
    
    # Verificar se arquivo .env existe
    env_file = os.path.join(os.getcwd(), '.env')
    if os.path.exists(env_file):
        print(f"   📁 Arquivo .env encontrado: {env_file}")
    else:
        print(f"   ❌ Arquivo .env NÃO encontrado em: {env_file}")
    print()

class DatabaseSeeder:
    def __init__(self):
        self.conn = None
        self.minio_client = None
        self.setup_connections()
    
    def setup_connections(self):
        print_config_debug()
        
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.conn.autocommit = True
            print("Conectado ao PostgreSQL")
            
            self.minio_client = Minio(
                MINIO_CONFIG["endpoint"],
                access_key=MINIO_CONFIG["access_key"],
                secret_key=MINIO_CONFIG["secret_key"],
                secure=MINIO_CONFIG["secure"]
            )
            
            if not self.minio_client.bucket_exists(MINIO_CONFIG["bucket"]):
                self.minio_client.make_bucket(MINIO_CONFIG["bucket"])
                print(f"Bucket '{MINIO_CONFIG['bucket']}' criado")
            else:
                print(f"Conectado ao MinIO - bucket '{MINIO_CONFIG['bucket']}'")
                
        except Exception as e:
            print(f"Erro ao conectar: {e}")
            sys.exit(1)
    
    def clear_existing_data(self):
        print("🧹 Limpando dados existentes...")
        
        with self.conn.cursor() as cur:
            # Ordem inversa devido às foreign keys
            tables_to_clear = [
                "detection", "capture", "image", "camera", "species", "users"
            ]
            
            for table in tables_to_clear:
                try:
                    cur.execute(f"DELETE FROM {table}")
                    print(f"   🗑️ Tabela '{table}' limpa")
                except Exception as e:
                    print(f"   ⚠️ Erro ao limpar '{table}': {e}")
        
        try:
            objects = self.minio_client.list_objects(MINIO_CONFIG["bucket"], recursive=True)
            for obj in objects:
                self.minio_client.remove_object(MINIO_CONFIG["bucket"], obj.object_name)
            print("   🗑️ MinIO bucket limpo")
        except Exception as e:
            print(f"   ⚠️ Erro ao limpar MinIO: {e}")
    
    def create_test_image(self, species_name: str, confidence: float, filename: str) -> bytes:
        img = Image.new('RGB', (1280, 720), color=(34, 139, 34))  # Verde floresta
        draw = ImageDraw.Draw(img)
        
        # Adicionar fundo gradiente simples
        for y in range(720):
            shade = int(34 + (y / 720) * 50)  # Gradiente verde
            draw.rectangle([0, y, 1280, y+1], fill=(shade, 139, shade))
        
        # Adicionar "animal" (retângulo colorido)
        animal_colors = {
            'jaguar': (255, 165, 0),    # Laranja
            'capybara': (139, 69, 19),  # Marrom
            'toucan': (255, 20, 147),   # Rosa
            'anteater': (105, 105, 105) # Cinza
        }
        
        animal_color = animal_colors.get(species_name, (255, 255, 255))
        
        # Desenhar "animal" 
        animal_x = random.randint(200, 800)
        animal_y = random.randint(150, 400)
        animal_w = random.randint(150, 300)
        animal_h = random.randint(100, 200)
        
        draw.rectangle([animal_x, animal_y, animal_x + animal_w, animal_y + animal_h], 
                      fill=animal_color, outline=(255, 255, 255), width=3)
        
        # Adicionar caixa de detecção
        bbox_padding = 20
        draw.rectangle([animal_x - bbox_padding, animal_y - bbox_padding, 
                       animal_x + animal_w + bbox_padding, animal_y + animal_h + bbox_padding], 
                      outline=(255, 0, 0), width=4)
        
        try:
            font = ImageFont.load_default()
        except:
            font = None
        
        detection_text = f"{species_name.upper()} ({confidence:.1%})"
        draw.text((animal_x - bbox_padding, animal_y - bbox_padding - 30), 
                 detection_text, fill=(255, 0, 0), font=font)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        info_text = f"Arquivo: {filename}\nTimestamp: {timestamp}\nEspécie: {species_name}"
        draw.text((50, 50), info_text, fill=(255, 255, 255), font=font)
        
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=85)
        buffer.seek(0)
        return buffer.getvalue()
    
    def upload_image_to_minio(self, image_data: bytes, filename: str) -> str:
        try:
            data_stream = io.BytesIO(image_data)
            self.minio_client.put_object(
                bucket_name=MINIO_CONFIG["bucket"],
                object_name=filename,
                data=data_stream,
                length=len(image_data),
                content_type="image/jpeg"
            )
            return filename
        except Exception as e:
            print(f"Erro ao fazer upload da imagem {filename}: {e}")
            return None
    
    def seed_users(self):
        print("👥 Criando usuários...")
        
        users = [
            ("admin", "admin"),
            ("operator", "operator123"),
        ]
        
        with self.conn.cursor() as cur:
            for username, password in users:
                # Hash da senha usando bcrypt
                password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                
                cur.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    (username, password_hash)
                )
                print(f"   👤 Usuário '{username}' criado")
    
    def seed_species(self):
        print("🐾 Criando espécies...")
        
        species = [
            ("jaguar", "Jaguar"),
            ("capybara", "Capivara"),
            ("toucan", "Tucano"),
            ("anteater", "Tamanduá")
        ]
        
        with self.conn.cursor() as cur:
            for label, name in species:
                cur.execute(
                    "INSERT INTO species (label, name) VALUES (%s, %s)",
                    (label, name)
                )
                print(f"   🐾 Espécie '{name}' ({label}) criada")
    
    def seed_cameras(self) -> List[str]:
        print("📷 Criando câmeras...")
        
        cameras = [
            ("192.168.1.101", "CAM001"),
            ("192.168.1.102", "CAM002"), 
            ("192.168.1.103", "CAM003"),
            ("192.168.1.104", "CAM004")
        ]
        
        camera_ids = []
        with self.conn.cursor() as cur:
            for ip, code in cameras:
                camera_id = str(uuid.uuid4())
                cur.execute(
                    "INSERT INTO camera (id, ip, code) VALUES (%s, %s, %s)",
                    (camera_id, ip, code)
                )
                camera_ids.append(camera_id)
                print(f"   📷 Câmera '{code}' ({ip}) criada")
        
        return camera_ids
    
    def seed_detections(self, camera_ids: List[str]):
        print("🔍 Criando detecções com imagens...")
        
        # Definir detecções para criar
        detections_data = [
            {
                "species": "jaguar",
                "confidence": 0.95,
                "location": "Trilha da Mata Atlântica",
                "weather": "Ensolarado",
                "hours_ago": 2
            },
            {
                "species": "capybara", 
                "confidence": 0.87,
                "location": "Margem do Rio",
                "weather": "Nublado",
                "hours_ago": 5
            },
            {
                "species": "toucan",
                "confidence": 0.92,
                "location": "Topo das Árvores",
                "weather": "Parcialmente nublado",
                "hours_ago": 1
            },
            {
                "species": "anteater",
                "confidence": 0.78,
                "location": "Campo Aberto",
                "weather": "Chuvoso",
                "hours_ago": 8
            },
            {
                "species": "jaguar",
                "confidence": 0.89,
                "location": "Trilha Noturna",
                "weather": "Limpo",
                "hours_ago": 12
            },
            {
                "species": "capybara",
                "confidence": 0.93,
                "location": "Lagoa Central",
                "weather": "Neblina",
                "hours_ago": 6
            }
        ]
        
        with self.conn.cursor() as cur:
            for i, detection_data in enumerate(detections_data):
                # Gerar IDs únicos
                image_id = str(uuid.uuid4())
                capture_id = str(uuid.uuid4())
                detection_id = str(uuid.uuid4())
                
                # Gerar filename único
                timestamp_str = (datetime.now() - timedelta(hours=detection_data["hours_ago"])).strftime("%Y%m%dT%H%M%SZ")
                filename = f"{timestamp_str}_{detection_data['species']}_{i+1}.jpg"
                
                # Criar e fazer upload da imagem
                image_data = self.create_test_image(
                    detection_data["species"], 
                    detection_data["confidence"], 
                    filename
                )
                
                uploaded_filename = self.upload_image_to_minio(image_data, filename)
                if not uploaded_filename:
                    print(f"   ⚠️ Pulando detecção {i+1} - erro no upload da imagem")
                    continue
                
                # Inserir image
                cur.execute("""
                    INSERT INTO image (id, image_url_raw, image_url_processed, description) 
                    VALUES (%s, %s, %s, %s)
                """, (
                    image_id,
                    uploaded_filename,  # Nome do arquivo no MinIO
                    uploaded_filename,  # Mesmo arquivo para processed por enquanto
                    f"Detecção de {detection_data['species']} - {detection_data['location']}"
                ))
                
                # Inserir capture
                captured_at = datetime.now() - timedelta(hours=detection_data["hours_ago"])
                camera_id = random.choice(camera_ids)
                
                cur.execute("""
                    INSERT INTO capture (id, camera_id, image_id, captured_at, weather, location) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    capture_id,
                    camera_id, 
                    image_id,
                    captured_at,
                    detection_data["weather"],
                    detection_data["location"]
                ))
                
                # Inserir detection
                # Gerar bbox aleatória mas consistente
                x1, y1 = random.randint(100, 500), random.randint(100, 300)
                x2, y2 = x1 + random.randint(150, 300), y1 + random.randint(100, 200)
                bbox = f"({x1},{y1}),({x2},{y2})"
                
                cur.execute("""
                    INSERT INTO detection (id, species_label, capture_id, image_id, confidence, bbox) 
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    detection_id,
                    detection_data["species"],
                    capture_id,
                    image_id,
                    detection_data["confidence"],
                    bbox
                ))
                
                print(f"   Detecção {i+1}: {detection_data['species']} ({detection_data['confidence']:.0%}) - {filename}")
    
    def verify_seed(self):
        print("\n🔍 Verificando dados criados...")
        
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Contar registros por tabela
            tables = ["users", "species", "camera", "image", "capture", "detection"]
            
            for table in tables:
                cur.execute(f"SELECT COUNT(*) as count FROM {table}")
                count = cur.fetchone()["count"]
                print(f"   📊 {table}: {count} registros")
            
            # Mostrar algumas detecções
            cur.execute("""
                SELECT d.species_label, d.confidence, c.location, i.image_url_raw, c.captured_at
                FROM detection d
                JOIN capture c ON d.capture_id = c.id  
                JOIN image i ON d.image_id = i.id
                ORDER BY c.captured_at DESC
                LIMIT 3
            """)
            
            detections = cur.fetchall()
            print("\n📝 Últimas detecções criadas:")
            for det in detections:
                print(f"   🔍 {det['species_label']} ({det['confidence']:.0%}) - {det['image_url_raw']}")
                print(f"      📍 {det['location']} - {det['captured_at']}")
        
        # Verificar MinIO
        try:
            objects = list(self.minio_client.list_objects(MINIO_CONFIG["bucket"]))
            print(f"\n📦 MinIO: {len(objects)} imagens no bucket '{MINIO_CONFIG['bucket']}'")
            for obj in objects[:3]:
                print(f"   🖼️ {obj.object_name} ({obj.size} bytes)")
        except Exception as e:
            print(f"Erro ao verificar MinIO: {e}")
    
    def run(self, clear_existing: bool = True):
        print("🌱 Iniciando processo de seed...")
        
        try:
            if clear_existing:
                self.clear_existing_data()
            
            # Executar seeds em ordem
            self.seed_users()
            self.seed_species()
            camera_ids = self.seed_cameras()
            self.seed_detections(camera_ids)
            
            # Verificar resultados
            self.verify_seed()
            
            print("\n🎉 Seed executado com sucesso!")
            print(f"🔗 Teste o sistema em:")
            print(f"   - Backend: http://localhost:3333/docs")
            print(f"   - Frontend: http://localhost:5173")
            print(f"   - MinIO Console: http://localhost:9001")
            
        except Exception as e:
            print(f"Erro durante o seed: {e}")
            raise
        finally:
            if self.conn:
                self.conn.close()

def main():
    print("🌱 Database & MinIO Seeder")
    print("=" * 50)
    
    # Verificar dependências
    try:
        import psycopg2
        import bcrypt
        from minio import Minio
        from PIL import Image
    except ImportError as e:
        print(f"Dependência faltando: {e}")
        print("💡 Execute: pip install -r requirements.txt")
        print("   ou: pip install psycopg2-binary bcrypt minio pillow python-dotenv")
        sys.exit(1)
    
    # Executar seed
    seeder = DatabaseSeeder()
    seeder.run(clear_existing=True)

if __name__ == "__main__":
    main()