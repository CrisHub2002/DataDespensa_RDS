"""Configuración común del proyecto DataDespensa AWS.

Carga las variables del archivo .env y centraliza los nombres de tablas.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# --- RDS / MySQL ---
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "admin")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "datadespensa")

# --- AWS ---
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

# --- DynamoDB ---
DYNAMODB_PREFIX = os.getenv("DYNAMODB_PREFIX", "datadespensa_")
TABLE_LOTES = f"{DYNAMODB_PREFIX}lotes"
TABLE_ENTREGAS = f"{DYNAMODB_PREFIX}entregas"
TABLE_RUTAS = f"{DYNAMODB_PREFIX}rutas"

LSI_ENTREGAS = "estado-index"
GSI_RUTAS = "voluntario-fecha-index"
