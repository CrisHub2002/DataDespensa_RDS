"""Utilidades comunes: salida JSON y ejecución guiada de funciones."""
from __future__ import annotations

import json
import sys
from datetime import date, datetime, time
from decimal import Decimal
from typing import Any, Callable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def json_default(obj: Any) -> Any:
    """Convierte Decimal y fechas de MySQL/DynamoDB a tipos JSON."""
    if isinstance(obj, Decimal):
        if obj == obj.to_integral_value():
            return int(obj)
        return float(obj)
    if isinstance(obj, (datetime, date, time)):
        return obj.isoformat()
    raise TypeError(f"Tipo no serializable: {type(obj)!r}")


def imprimir_json(datos: Any) -> None:
    print(json.dumps(datos, indent=2, ensure_ascii=False, default=json_default))


def ejecutar(nombre: str, descripcion: str, funcion: Callable[[], Any]) -> Any:
    """Ejecuta una funcionalidad mostrando qué se va a hacer y su resultado."""
    print("\n" + "=" * 78)
    print(f"FUNCIÓN: {nombre}")
    print(f"QUÉ HACE: {descripcion}")
    print("=" * 78)
    resultado = funcion()
    imprimir_json(resultado)
    return resultado
