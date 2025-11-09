#!/usr/bin/env python3
"""
Script para rodar migrations do Alembic automaticamente no startup
"""
import os
import time
import psycopg2
from alembic.config import Config
from alembic import command


def wait_for_db():
    """Aguarda PostgreSQL ficar disponível"""
    db_config = {
        'host': os.getenv('DB_HOST', 'timescaledb'),
        'user': os.getenv('POSTGRES_USER', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD', 'postgres'),
        'database': os.getenv('POSTGRES_DB', 'postgres')
    }
    
    max_retries = 30
    retry_count = 0
    
    print("=" * 50)
    print("Waiting for PostgreSQL...")
    print("=" * 50)
    
    while retry_count < max_retries:
        try:
            conn = psycopg2.connect(**db_config)
            conn.close()
            print("✓ PostgreSQL is ready!\n")
            return True
        except psycopg2.OperationalError:
            retry_count += 1
            print(f"  Attempt {retry_count}/{max_retries}...")
            time.sleep(1)
    
    raise Exception("PostgreSQL did not become available in time")


def run_alembic_migrations():
    """Executa migrations do Alembic"""
    print("=" * 50)
    print("Running Alembic Migrations")
    print("=" * 50)
    
    # Configura Alembic
    alembic_cfg = Config("alembic.ini")
    
    try:
        # Roda upgrade para a versão mais recente (head)
        command.upgrade(alembic_cfg, "head")
        print("\n✓ All migrations applied successfully!\n")
    except Exception as e:
        print(f"\n✗ Migration error: {e}\n")
        raise


if __name__ == "__main__":
    wait_for_db()
    run_alembic_migrations()
    print("=" * 50)
    print("Starting Application...")
    print("=" * 50)
