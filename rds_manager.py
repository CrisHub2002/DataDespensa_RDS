"""Gestión de la base de datos RDS (MySQL) de DataDespensa.

Funcionalidades:
1. Crear la base de datos.
2. Crear las 14 tablas del esquema.
3. Insertar datos de prueba idempotentes.
4. Ejecutar 3 consultas y mostrar los resultados en JSON.
"""
from __future__ import annotations

import re
from datetime import date, timedelta
from pathlib import Path

import pymysql
from pymysql.cursors import DictCursor

from config import BASE_DIR, DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER
from utils import ejecutar

INIT_SQL = BASE_DIR / "init.sql"
SEED_SQL = BASE_DIR / "seed.sql"


def validar_config() -> None:
    if not DB_PASSWORD:
        raise RuntimeError(
            "Falta DB_PASSWORD. Copia .env.example a .env y rellena las credenciales."
        )
    if not re.fullmatch(r"[A-Za-z0-9_]+", DB_NAME):
        raise ValueError("DB_NAME solo puede contener letras, numeros y guiones bajos.")


def conectar(database: str | None = None):
    """Devuelve una conexión PyMySQL. Si database es None, no selecciona BD."""
    validar_config()
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=database,
        charset="utf8mb4",
        cursorclass=DictCursor,
        autocommit=False,
    )


def leer_sentencias(archivo: Path) -> list[str]:
    """Lee un archivo .sql y devuelve sentencias sin comentarios de línea."""
    if not archivo.exists():
        raise FileNotFoundError(f"No existe el archivo SQL: {archivo}")

    lineas = []
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        if linea.strip().startswith("--"):
            continue
        lineas.append(linea)

    contenido = "\n".join(lineas)
    return [s.strip() for s in contenido.split(";") if s.strip()]


def crear_base_de_datos():
    conn = conectar(database=None)
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        conn.commit()
        return {
            "ok": True,
            "base_de_datos": DB_NAME,
            "mensaje": "Base de datos creada o ya existente.",
        }
    finally:
        conn.close()


def crear_tablas():
    sentencias = [
        s for s in leer_sentencias(INIT_SQL) if s.upper().startswith("CREATE TABLE")
    ]
    conn = conectar(database=DB_NAME)
    try:
        with conn.cursor() as cur:
            for sentencia in sentencias:
                cur.execute(sentencia)
        conn.commit()
        with conn.cursor() as cur:
            cur.execute("SHOW TABLES")
            tablas = [list(fila.values())[0] for fila in cur.fetchall()]
        return {"ok": True, "total_tablas": len(tablas), "tablas": tablas}
    finally:
        conn.close()


def insertar_datos_prueba():
    sentencias = leer_sentencias(SEED_SQL)
    conn = conectar(database=DB_NAME)
    try:
        with conn.cursor() as cur:
            for sentencia in sentencias:
                cur.execute(sentencia)
        conn.commit()

        tablas = [
            "zonas",
            "categorias_producto",
            "donantes",
            "productos",
            "donaciones",
            "detalle_donacion",
            "lotes",
        ]
        conteos = {}
        with conn.cursor() as cur:
            for tabla in tablas:
                cur.execute(f"SELECT COUNT(*) AS total FROM `{tabla}`")
                conteos[tabla] = cur.fetchone()["total"]
        return {"ok": True, "filas_por_tabla": conteos}
    finally:
        conn.close()


def _consulta(sql: str, params: tuple | None = None):
    conn = conectar(database=DB_NAME)
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()
    finally:
        conn.close()


def consulta_1():
    """Donaciones recibidas por zona y tipo de donante (JOIN + GROUP BY)."""
    return _consulta(
        """
        SELECT
            z.nombre AS zona,
            d.tipo_donante AS tipo_donante,
            COUNT(DISTINCT don.id_donacion) AS donaciones,
            COUNT(dd.id_detalle_donacion) AS lineas,
            ROUND(SUM(dd.precio_estimado), 2) AS valor_estimado,
            ROUND(AVG(dd.precio_estimado), 2) AS precio_medio_linea
        FROM donaciones AS don
        JOIN donantes AS d
            ON d.id_donante = don.id_donante
        JOIN zonas AS z
            ON z.id_zona = don.id_zona
        JOIN detalle_donacion AS dd
            ON dd.id_donacion = don.id_donacion
        WHERE don.estado = 'recibida'
          AND don.fecha >= CURRENT_DATE - INTERVAL 12 MONTH
        GROUP BY z.nombre, d.tipo_donante
        ORDER BY valor_estimado DESC, donaciones DESC
        LIMIT 20
        """
    )


def consulta_2():
    """Lotes disponibles que caducan en los próximos 30 días."""
    return _consulta(
        """
        SELECT
            l.codigo_lote,
            p.nombre AS producto,
            c.nombre AS categoria,
            l.cantidad_disponible,
            dd.unidad,
            l.fecha_caducidad,
            DATEDIFF(l.fecha_caducidad, CURRENT_DATE) AS dias_para_caducar
        FROM lotes AS l
        JOIN detalle_donacion AS dd
            ON dd.id_detalle_donacion = l.id_detalle_donacion
        JOIN productos AS p
            ON p.id_producto = dd.id_producto
        JOIN categorias_producto AS c
            ON c.id_categoria = p.id_categoria
        WHERE l.estado = 'disponible'
          AND l.fecha_caducidad BETWEEN CURRENT_DATE
              AND DATE_ADD(CURRENT_DATE, INTERVAL 30 DAY)
        ORDER BY l.fecha_caducidad ASC
        """
    )


def consulta_3():
    """Productos más donados, separando por unidad de medida."""
    return _consulta(
        """
        SELECT
            p.nombre AS producto,
            c.nombre AS categoria,
            dd.unidad,
            SUM(dd.cantidad) AS cantidad_total,
            COUNT(DISTINCT dd.id_donacion) AS donaciones
        FROM detalle_donacion AS dd
        JOIN productos AS p
            ON p.id_producto = dd.id_producto
        JOIN categorias_producto AS c
            ON c.id_categoria = p.id_categoria
        GROUP BY p.id_producto, p.nombre, c.nombre, dd.unidad
        ORDER BY cantidad_total DESC, producto ASC
        """
    )


def donaciones_filtradas(estado: str = "recibida", dias: int = 365):
    """Consulta filtrada que usará el informe final RDS + DynamoDB."""
    fecha_desde = (date.today() - timedelta(days=dias)).isoformat()
    return _consulta(
        """
        SELECT
            don.id_donacion,
            don.fecha,
            dn.nombre AS donante,
            dn.tipo_donante,
            z.nombre AS zona,
            don.estado,
            don.valor_estimado
        FROM donaciones AS don
        JOIN donantes AS dn
            ON dn.id_donante = don.id_donante
        JOIN zonas AS z
            ON z.id_zona = don.id_zona
        WHERE don.estado = %s
          AND don.fecha >= %s
        ORDER BY don.fecha DESC
        """,
        (estado, fecha_desde),
    )


def main():
    ejecutar(
        "crear_base_de_datos",
        "Crea la base de datos indicada en DB_NAME si todavía no existe.",
        crear_base_de_datos,
    )
    ejecutar(
        "crear_tablas",
        "Crea las 14 tablas del esquema definido en init.sql.",
        crear_tablas,
    )
    ejecutar(
        "insertar_datos_prueba",
        "Inserta datos de prueba en las tablas necesarias para las consultas.",
        insertar_datos_prueba,
    )
    ejecutar(
        "consulta_1",
        "Donaciones recibidas por zona y tipo de donante (JOIN + GROUP BY).",
        consulta_1,
    )
    ejecutar(
        "consulta_2",
        "Lotes disponibles que caducan en los próximos 30 días.",
        consulta_2,
    )
    ejecutar(
        "consulta_3",
        "Productos más donados, agrupados por producto y unidad.",
        consulta_3,
    )


if __name__ == "__main__":
    main()
