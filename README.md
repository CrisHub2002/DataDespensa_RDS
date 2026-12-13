# DataDespensa · RDS + DynamoDB en AWS

Práctica de AWS con dos partes:

1. **RDS MySQL**: crear base de datos, tablas y ejecutar 3 consultas en JSON.
2. **DynamoDB**: 3 tablas (una sin índice, una con LSI y otra con GSI) con CRUD, filtros, borrado condicional y PartiQL.
3. **Informe final**: une datos filtrados de RDS y DynamoDB en `reporte_final.json`.

## Estructura

```text
AWS/
├── init.sql               # esquema MySQL: 14 tablas
├── seed.sql               # datos de prueba
├── config.py              # configuración y nombres de tablas
├── utils.py               # salida JSON y encabezados
├── rds_manager.py         # gestión de RDS + 3 consultas
├── dynamodb_manager.py    # gestión de DynamoDB
├── reporte_final.py       # JSON único RDS + DynamoDB
├── limpiar_dynamodb.py    # borra las tablas DynamoDB
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 1. Instalar dependencias

```powershell
cd C:\Users\Demenx\Downloads\AWS
py -m venv .venv
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 2. Configurar el entorno

Copia `.env.example` a `.env` y rellena los valores:

```powershell
Copy-Item .env.example .env
```

Para probar en local con el Docker de MySQL:

```env
DB_HOST=localhost
DB_PORT=3307
DB_USER=user
DB_PASSWORD=password
DB_NAME=datadespensa
```

Para RDS, cambia `DB_HOST` por el endpoint y `DB_PORT=3306`, y usa el usuario/contraseña maestros de la instancia.

## 3. Probar RDS en local (sin gastar AWS)

Arranca el MySQL de Docker:

```powershell
cd C:\Users\Demenx\Downloads\DataDespensa\02_Practica\2.1_MySQL_Docker_DBeaver
docker compose up -d --build
```

Después:

```powershell
cd C:\Users\Demenx\Downloads\AWS
.\.venv\Scripts\python.exe rds_manager.py
```

Debe mostrar:

- La base de datos creada.
- Las 14 tablas.
- El recuento de filas insertadas.
- Las 3 consultas en JSON.

## 4. Crear la instancia RDS en AWS

En la consola de AWS Academy:

- RDS → Create database → **Standard create**.
- MySQL 8.0.x.
- Free tier.
- Identificador: `datadespensa-db`.
- Usuario maestro: `admin`.
- Contraseña: apúntala.
- `db.t3.micro` o `db.t4g.micro`.
- 20 GiB, sin autoscaling.
- Public access: **Yes**.
- Security group nuevo con entrada **MySQL 3306 desde tu IP**.
- Initial database name: **vacío** (la crea `rds_manager.py`).
- Backup retention: 0.
- Deletion protection: off.

Copia el endpoint y actualiza `.env`.

## 5. Configurar credenciales de AWS

En el Learner Lab:

- Pulsa **Start Lab** y espera a que el punto de AWS esté verde.
- Entra en **AWS Details**.
- Copia `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` y `AWS_SESSION_TOKEN` en `.env`.

> Las credenciales de Academy caducan al terminar la sesión. No las subas a Git.

## 6. Ejecutar la parte de AWS

Con RDS disponible y `.env` correcto:

```powershell
.\.venv\Scripts\python.exe rds_manager.py
.\.venv\Scripts\python.exe dynamodb_manager.py
.\.venv\Scripts\python.exe reporte_final.py
```

`reporte_final.py` crea `reporte_final.json` en esta carpeta.

## 7. Limpieza para no gastar crédito

1. Elimina la instancia RDS:
   - Databases → seleccionar `datadespensa-db` → Delete.
   - **No final snapshot**.
   - Desactiva deletion protection si está activa.
2. Elimina las tablas DynamoDB:

```powershell
.\.venv\Scripts\python.exe limpiar_dynamodb.py
```

3. Pulsa **End Lab**.

## Diseño de DynamoDB

| Tabla | Índice | Partition key | Sort key |
|---|---|---|---|
| `datadespensa_lotes` | Ninguno | `codigo_lote` | — |
| `datadespensa_entregas` | LSI `estado-index` | `id_familia` | `fecha_entrega` |
| `datadespensa_rutas` | GSI `voluntario-fecha-index` | `id_ruta` | — |

El GSI de rutas usa `id_voluntario` como partition key y `fecha` como sort key.

## Notas

- `init.sql` crea las 14 tablas; `seed.sql` solo llena las 7 necesarias para las consultas.
- Los `INSERT IGNORE` permiten repetir el script sin errores de duplicados.
- El script de DynamoDB crea 4 registros por tabla para poder eliminar algunos y seguir teniendo datos para los filtros.
- En DynamoDB no se puede borrar directamente “a través” de un GSI: se consulta el GSI para localizar la clave primaria y luego se borra en la tabla base con `ConditionExpression`.
