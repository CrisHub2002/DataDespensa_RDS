"""Elimina las tablas DynamoDB del proyecto para evitar costes."""
from __future__ import annotations

from botocore.exceptions import ClientError

from config import TABLE_ENTREGAS, TABLE_LOTES, TABLE_RUTAS
from dynamodb_manager import get_client


def main():
    cliente = get_client()
    for tabla in (TABLE_LOTES, TABLE_ENTREGAS, TABLE_RUTAS):
        try:
            cliente.delete_table(TableName=tabla)
            print(f"Eliminada: {tabla}")
        except ClientError as error:
            if error.response["Error"]["Code"] == "ResourceNotFoundException":
                print(f"No existía: {tabla}")
            else:
                raise


if __name__ == "__main__":
    main()
