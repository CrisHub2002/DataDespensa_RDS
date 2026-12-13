"""Gestión de las tablas DynamoDB de DataDespensa.

Tablas:
- datadespensa_lotes    -> sin índice secundario.
- datadespensa_entregas -> con LSI sobre "estado".
- datadespensa_rutas    -> con GSI sobre "id_voluntario" + "fecha".

Incluye creación de tablas, 4 registros por tabla, CRUD, scan,
filtros, borrado condicional y PartiQL.
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Attr, Key
from boto3.dynamodb.types import TypeDeserializer
from botocore.exceptions import ClientError

from config import (
    AWS_REGION,
    GSI_RUTAS,
    LSI_ENTREGAS,
    TABLE_ENTREGAS,
    TABLE_LOTES,
    TABLE_RUTAS,
)
from utils import ejecutar


def _fecha(dias: int = 0) -> str:
    return (date.today() + timedelta(days=dias)).isoformat()


def get_resource():
    return boto3.resource("dynamodb", region_name=AWS_REGION)


def get_client():
    return boto3.client("dynamodb", region_name=AWS_REGION)


def get_table(nombre: str):
    return get_resource().Table(nombre)


def _crear_tabla(nombre, key_schema, attribute_definitions, lsi=None, gsi=None):
    cliente = get_client()
    existentes = cliente.list_tables()["TableNames"]
    if nombre in existentes:
        return {"tabla": nombre, "estado": "ya existía"}

    kwargs = {
        "TableName": nombre,
        "KeySchema": key_schema,
        "AttributeDefinitions": attribute_definitions,
        "BillingMode": "PAY_PER_REQUEST",
    }
    if lsi:
        kwargs["LocalSecondaryIndexes"] = lsi
    if gsi:
        kwargs["GlobalSecondaryIndexes"] = gsi

    try:
        cliente.create_table(**kwargs)
    except ClientError as error:
        if error.response["Error"]["Code"] != "ResourceInUseException":
            raise

    cliente.get_waiter("table_exists").wait(TableName=nombre)
    return {"tabla": nombre, "estado": "creada"}


def crear_tablas():
    resultados = []

    resultados.append(
        _crear_tabla(
            TABLE_LOTES,
            [{"AttributeName": "codigo_lote", "KeyType": "HASH"}],
            [{"AttributeName": "codigo_lote", "AttributeType": "S"}],
        )
    )

    resultados.append(
        _crear_tabla(
            TABLE_ENTREGAS,
            [
                {"AttributeName": "id_familia", "KeyType": "HASH"},
                {"AttributeName": "fecha_entrega", "KeyType": "RANGE"},
            ],
            [
                {"AttributeName": "id_familia", "AttributeType": "S"},
                {"AttributeName": "fecha_entrega", "AttributeType": "S"},
                {"AttributeName": "estado", "AttributeType": "S"},
            ],
            lsi=[
                {
                    "IndexName": LSI_ENTREGAS,
                    "KeySchema": [
                        {"AttributeName": "id_familia", "KeyType": "HASH"},
                        {"AttributeName": "estado", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
        )
    )

    resultados.append(
        _crear_tabla(
            TABLE_RUTAS,
            [{"AttributeName": "id_ruta", "KeyType": "HASH"}],
            [
                {"AttributeName": "id_ruta", "AttributeType": "S"},
                {"AttributeName": "id_voluntario", "AttributeType": "S"},
                {"AttributeName": "fecha", "AttributeType": "S"},
            ],
            gsi=[
                {
                    "IndexName": GSI_RUTAS,
                    "KeySchema": [
                        {"AttributeName": "id_voluntario", "KeyType": "HASH"},
                        {"AttributeName": "fecha", "KeyType": "RANGE"},
                    ],
                    "Projection": {"ProjectionType": "ALL"},
                }
            ],
        )
    )

    return resultados


def insertar_registros():
    lotes = get_table(TABLE_LOTES)
    for item in [
        {
            "codigo_lote": "LOTE-2026-0001-01",
            "id_lote": 1,
            "id_producto": 1,
            "nombre_producto": "Arroz",
            "cantidad_disponible": Decimal("25.0"),
            "unidad": "kg",
            "fecha_entrada": _fecha(-5),
            "fecha_caducidad": _fecha(5),
            "estado": "disponible",
            "ubicacion": "Almacén A",
            "id_zona": 1,
        },
        {
            "codigo_lote": "LOTE-2026-0001-02",
            "id_lote": 2,
            "id_producto": 2,
            "nombre_producto": "Leche",
            "cantidad_disponible": Decimal("12.0"),
            "unidad": "L",
            "fecha_entrada": _fecha(-3),
            "fecha_caducidad": _fecha(12),
            "estado": "disponible",
            "ubicacion": "Cámara B",
            "id_zona": 2,
        },
        {
            "codigo_lote": "LOTE-2026-0001-03",
            "id_lote": 3,
            "id_producto": 3,
            "nombre_producto": "Manzanas",
            "cantidad_disponible": Decimal("8.0"),
            "unidad": "kg",
            "fecha_entrada": _fecha(-2),
            "fecha_caducidad": _fecha(3),
            "estado": "reservado",
            "ubicacion": "Almacén A",
            "id_zona": 1,
        },
        {
            "codigo_lote": "LOTE-2026-0001-04",
            "id_lote": 4,
            "id_producto": 4,
            "nombre_producto": "Yogur",
            "cantidad_disponible": Decimal("0.0"),
            "unidad": "ud",
            "fecha_entrada": _fecha(-30),
            "fecha_caducidad": _fecha(-1),
            "estado": "caducado",
            "ubicacion": "Almacén C",
            "id_zona": 2,
        },
    ]:
        lotes.put_item(Item=item)

    entregas = get_table(TABLE_ENTREGAS)
    for item in [
        {
            "id_familia": "FAM-0001",
            "fecha_entrega": "2026-11-20",
            "id_entrega": 1,
            "estado": "entregada",
            "id_zona": 1,
            "observaciones": "Entrega completa",
        },
        {
            "id_familia": "FAM-0001",
            "fecha_entrega": "2026-11-25",
            "id_entrega": 2,
            "estado": "planificada",
            "id_zona": 1,
            "observaciones": "Pendiente de reparto",
        },
        {
            "id_familia": "FAM-0002",
            "fecha_entrega": "2026-11-22",
            "id_entrega": 3,
            "estado": "entregada",
            "id_zona": 2,
            "observaciones": "Entrega parcial",
        },
        {
            "id_familia": "FAM-0003",
            "fecha_entrega": "2026-11-28",
            "id_entrega": 4,
            "estado": "fallida",
            "id_zona": 2,
            "observaciones": "Nadie en casa",
        },
    ]:
        entregas.put_item(Item=item)

    rutas = get_table(TABLE_RUTAS)
    for item in [
        {
            "id_ruta": "RUTA-001",
            "id_voluntario": "VOL-001",
            "fecha": _fecha(-2),
            "estado": "completada",
            "vehiculo": "Furgoneta",
            "km_estimados": Decimal("25.5"),
            "km_reales": Decimal("27.0"),
        },
        {
            "id_ruta": "RUTA-002",
            "id_voluntario": "VOL-001",
            "fecha": _fecha(-1),
            "estado": "en_curso",
            "vehiculo": "Furgoneta",
            "km_estimados": Decimal("30.0"),
            "km_reales": Decimal("0.0"),
        },
        {
            "id_ruta": "RUTA-003",
            "id_voluntario": "VOL-002",
            "fecha": _fecha(-3),
            "estado": "completada",
            "vehiculo": "Coche",
            "km_estimados": Decimal("18.0"),
            "km_reales": Decimal("18.5"),
        },
        {
            "id_ruta": "RUTA-004",
            "id_voluntario": "VOL-002",
            "fecha": _fecha(0),
            "estado": "planificada",
            "vehiculo": "Coche",
            "km_estimados": Decimal("12.0"),
            "km_reales": Decimal("0.0"),
        },
    ]:
        rutas.put_item(Item=item)

    return {
        "lotes": lotes.scan(Select="COUNT")["Count"],
        "entregas": entregas.scan(Select="COUNT")["Count"],
        "rutas": rutas.scan(Select="COUNT")["Count"],
    }


def _scan_all(nombre: str):
    tabla = get_table(nombre)
    items = []
    respuesta = tabla.scan()
    items.extend(respuesta.get("Items", []))
    while "LastEvaluatedKey" in respuesta:
        respuesta = tabla.scan(ExclusiveStartKey=respuesta["LastEvaluatedKey"])
        items.extend(respuesta.get("Items", []))
    return items


def obtener_un_registro():
    lotes = get_table(TABLE_LOTES)
    entrega = get_table(TABLE_ENTREGAS)
    rutas = get_table(TABLE_RUTAS)

    entregas = entrega.query(
        IndexName=LSI_ENTREGAS,
        KeyConditionExpression=Key("id_familia").eq("FAM-0001")
        & Key("estado").eq("entregada"),
        Limit=1,
    ).get("Items", [])

    rutas_items = rutas.query(
        IndexName=GSI_RUTAS,
        KeyConditionExpression=Key("id_voluntario").eq("VOL-001")
        & Key("fecha").gte(_fecha(-5)),
        Limit=1,
    ).get("Items", [])

    return {
        "lotes": lotes.get_item(Key={"codigo_lote": "LOTE-2026-0001-01"}).get("Item"),
        "entregas": entregas[0] if entregas else None,
        "rutas": rutas_items[0] if rutas_items else None,
    }


def actualizar_un_registro():
    lotes = get_table(TABLE_LOTES)
    entrega = get_table(TABLE_ENTREGAS)
    rutas = get_table(TABLE_RUTAS)

    return {
        "lotes": lotes.update_item(
            Key={"codigo_lote": "LOTE-2026-0001-01"},
            UpdateExpression="SET cantidad_disponible = :c",
            ExpressionAttributeValues={":c": Decimal("20.0")},
            ReturnValues="ALL_NEW",
        ).get("Attributes"),
        "entregas": entrega.update_item(
            Key={"id_familia": "FAM-0001", "fecha_entrega": "2026-11-25"},
            UpdateExpression="SET observaciones = :o",
            ExpressionAttributeValues={":o": "Reparto iniciado"},
            ReturnValues="ALL_NEW",
        ).get("Attributes"),
        "rutas": rutas.update_item(
            Key={"id_ruta": "RUTA-002"},
            UpdateExpression="SET estado = :e, km_reales = :k",
            ExpressionAttributeValues={":e": "completada", ":k": Decimal("15.5")},
            ReturnValues="ALL_NEW",
        ).get("Attributes"),
    }


def eliminar_un_registro():
    get_table(TABLE_LOTES).delete_item(
        Key={"codigo_lote": "LOTE-2026-0001-04"}
    )
    get_table(TABLE_ENTREGAS).delete_item(
        Key={"id_familia": "FAM-0002", "fecha_entrega": "2026-11-22"}
    )
    get_table(TABLE_RUTAS).delete_item(Key={"id_ruta": "RUTA-003"})
    return {
        "lotes": "LOTE-2026-0001-04 eliminado",
        "entregas": "FAM-0002 / 2026-11-22 eliminado",
        "rutas": "RUTA-003 eliminada",
    }


def obtener_todos():
    return {
        "lotes": _scan_all(TABLE_LOTES),
        "entregas": _scan_all(TABLE_ENTREGAS),
        "rutas": _scan_all(TABLE_RUTAS),
    }


def scan_con_filtro():
    limite = _fecha(30)
    return {
        "lotes": get_table(TABLE_LOTES).scan(
            FilterExpression=Attr("estado").eq("disponible")
            & Attr("fecha_caducidad").lte(limite)
        ).get("Items", []),
        "entregas": get_table(TABLE_ENTREGAS).scan(
            FilterExpression=Attr("estado").eq("entregada")
        ).get("Items", []),
        "rutas_gsi": get_table(TABLE_RUTAS).scan(
            IndexName=GSI_RUTAS,
            FilterExpression=Attr("estado").eq("completada"),
        ).get("Items", []),
    }


def eliminacion_condicional():
    resultados = {}

    try:
        get_table(TABLE_LOTES).delete_item(
            Key={"codigo_lote": "LOTE-2026-0001-03"},
            ConditionExpression=Attr("estado").eq("reservado"),
        )
        resultados["lotes"] = "LOTE-2026-0001-03 eliminado (estado=reservado)"
    except ClientError as error:
        resultados["lotes"] = f"No eliminado: {error.response['Error']['Code']}"

    try:
        get_table(TABLE_ENTREGAS).delete_item(
            Key={"id_familia": "FAM-0003", "fecha_entrega": "2026-11-28"},
            ConditionExpression=Attr("estado").eq("fallida"),
        )
        resultados["entregas"] = "FAM-0003 eliminada (estado=fallida)"
    except ClientError as error:
        resultados["entregas"] = f"No eliminada: {error.response['Error']['Code']}"

    rutas = get_table(TABLE_RUTAS)
    respuesta = rutas.query(
        IndexName=GSI_RUTAS,
        KeyConditionExpression=Key("id_voluntario").eq("VOL-002"),
    )
    objetivo = next(
        (item for item in respuesta.get("Items", []) if item["id_ruta"] == "RUTA-004"),
        None,
    )
    if objetivo:
        try:
            rutas.delete_item(
                Key={"id_ruta": objetivo["id_ruta"]},
                ConditionExpression=Attr("estado").eq("planificada"),
            )
            resultados["rutas"] = (
                "RUTA-004 eliminada usando el GSI y condición estado=planificada"
            )
        except ClientError as error:
            resultados["rutas"] = f"No eliminada: {error.response['Error']['Code']}"
    else:
        resultados["rutas"] = "No se encontró RUTA-004 en el GSI"

    return resultados


def varios_filtros():
    limite = _fecha(30)
    return {
        "lotes": get_table(TABLE_LOTES).scan(
            FilterExpression=Attr("estado").eq("disponible")
            & Attr("cantidad_disponible").gt(Decimal("15"))
            & Attr("fecha_caducidad").lte(limite)
        ).get("Items", []),
        "entregas": get_table(TABLE_ENTREGAS).scan(
            FilterExpression=Attr("id_zona").eq(1)
            & Attr("estado").is_in(["entregada", "planificada"])
        ).get("Items", []),
        "rutas_gsi": get_table(TABLE_RUTAS).scan(
            IndexName=GSI_RUTAS,
            FilterExpression=Attr("estado").eq("completada")
            & Attr("km_reales").gt(Decimal("20")),
        ).get("Items", []),
    }


def partiql():
    cliente = get_client()
    deserializador = TypeDeserializer()
    consultas = {
        "lotes": f'SELECT * FROM "{TABLE_LOTES}" WHERE estado = \'disponible\'',
        "entregas": f'SELECT * FROM "{TABLE_ENTREGAS}" WHERE estado = \'entregada\'',
        "rutas": f'SELECT * FROM "{TABLE_RUTAS}" WHERE id_voluntario = \'VOL-001\'',
    }

    resultados = {}
    for nombre, sentencia in consultas.items():
        respuesta = cliente.execute_statement(Statement=sentencia)
        resultados[nombre] = [
            {clave: deserializador.deserialize(valor) for clave, valor in item.items()}
            for item in respuesta.get("Items", [])
        ]
    return resultados


def obtener_lotes_filtrados(estado: str = "disponible", dias: int = 30):
    """Filtro usado por el informe final RDS + DynamoDB."""
    return get_table(TABLE_LOTES).scan(
        FilterExpression=Attr("estado").eq(estado)
        & Attr("fecha_caducidad").lte(_fecha(dias))
    ).get("Items", [])


def obtener_rutas_por_voluntario(id_voluntario: str):
    """Consulta el GSI de rutas para el informe final."""
    return get_table(TABLE_RUTAS).query(
        IndexName=GSI_RUTAS,
        KeyConditionExpression=Key("id_voluntario").eq(id_voluntario),
    ).get("Items", [])


def main():
    ejecutar(
        "crear_tablas",
        "Crea las 3 tablas DynamoDB: lotes (sin índice), entregas (LSI) y rutas (GSI).",
        crear_tablas,
    )
    ejecutar(
        "insertar_registros",
        "Inserta 4 registros en cada tabla (mínimo requerido: 3).",
        insertar_registros,
    )
    ejecutar(
        "obtener_un_registro",
        "Obtiene un registro de cada tabla; en entregas usa el LSI y en rutas el GSI.",
        obtener_un_registro,
    )
    ejecutar(
        "actualizar_un_registro",
        "Actualiza un registro de cada tabla.",
        actualizar_un_registro,
    )
    ejecutar(
        "eliminar_un_registro",
        "Elimina un registro de cada tabla.",
        eliminar_un_registro,
    )
    ejecutar(
        "obtener_todos",
        "Obtiene todos los registros restantes de cada tabla con scan.",
        obtener_todos,
    )
    ejecutar(
        "scan_con_filtro",
        "Filtra con scan; en rutas usa el índice global (GSI).",
        scan_con_filtro,
    )
    ejecutar(
        "eliminacion_condicional",
        "Elimina condicionalmente; en rutas localiza el ítem mediante el GSI.",
        eliminacion_condicional,
    )
    ejecutar(
        "varios_filtros",
        "Aplica varios filtros combinados a cada tabla.",
        varios_filtros,
    )
    ejecutar(
        "partiql",
        "Ejecuta una sentencia PartiQL en cada tabla.",
        partiql,
    )


if __name__ == "__main__":
    main()
