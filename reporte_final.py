"""Informe final: une datos filtrados de RDS y DynamoDB en un único JSON."""
from __future__ import annotations

import json
from datetime import datetime

from config import BASE_DIR
from dynamodb_manager import obtener_lotes_filtrados, obtener_rutas_por_voluntario
from rds_manager import donaciones_filtradas
from utils import imprimir_json, json_default


def main():
    print("=" * 78)
    print("INFORME FINAL: RDS + DynamoDB")
    print("=" * 78)

    datos_rds = donaciones_filtradas(estado="recibida", dias=365)
    lotes = obtener_lotes_filtrados(estado="disponible", dias=30)
    rutas = obtener_rutas_por_voluntario("VOL-001")

    reporte = {
        "generado_en": datetime.now().isoformat(timespec="seconds"),
        "rds": {
            "filtro": "Donaciones con estado='recibida' en los últimos 365 días",
            "datos": datos_rds,
        },
        "dynamodb": {
            "filtro": "Lotes disponibles con caducidad en los próximos 30 días",
            "datos": lotes,
            "rutas_voluntario_VOL-001": rutas,
        },
    }

    salida = BASE_DIR / "reporte_final.json"
    with open(salida, "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, indent=2, ensure_ascii=False, default=json_default)

    print(f"Archivo generado: {salida}")
    imprimir_json(reporte)


if __name__ == "__main__":
    main()
