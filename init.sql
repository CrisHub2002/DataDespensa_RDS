-- ============================================================
-- DataDespensa · esquema de base de datos
-- Motor: MySQL 8.0.16 o superior
-- Motor elegido porque el archivo original ya usaba InnoDB,
-- utf8mb4_unicode_ci, BOOLEAN y sintaxis MySQL.
-- ============================================================

-- Si el contenedor ya crea la base de datos, esta parte no molesta.
CREATE DATABASE IF NOT EXISTS datadespensa
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE datadespensa;

SET NAMES utf8mb4;

-- Para reiniciar desde cero en local, descomenta esta línea:
-- DROP TABLE IF EXISTS alertas, detalle_entrega, paradas_ruta, entregas,
--     rutas, lotes, detalle_donacion, donaciones, voluntarios, familias,
--     productos, donantes, categorias_producto, zonas;

-- ============================================================
-- 1. ZONAS
-- ============================================================
CREATE TABLE IF NOT EXISTS zonas (
    id_zona INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    distrito VARCHAR(80) NULL,
    codigo_postal VARCHAR(10) NULL,
    latitud DECIMAL(9,6) NULL,
    longitud DECIMAL(9,6) NULL,
    poblacion_estimada INT NULL,
    activa BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_zonas_nombre_distrito UNIQUE (nombre, distrito),
    CONSTRAINT chk_zonas_poblacion
        CHECK (poblacion_estimada IS NULL OR poblacion_estimada >= 0),
    CONSTRAINT chk_zonas_latitud
        CHECK (latitud IS NULL OR latitud BETWEEN -90 AND 90),
    CONSTRAINT chk_zonas_longitud
        CHECK (longitud IS NULL OR longitud BETWEEN -180 AND 180)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 2. CATEGORIAS_PRODUCTO
-- ============================================================
CREATE TABLE IF NOT EXISTS categorias_producto (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL,
    id_categoria_padre INT NULL,
    descripcion TEXT NULL,
    activa BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_categorias_nombre UNIQUE (nombre),
    CONSTRAINT fk_categorias_padre
        FOREIGN KEY (id_categoria_padre)
        REFERENCES categorias_producto (id_categoria)
        ON DELETE SET NULL
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 3. DONANTES
-- ============================================================
CREATE TABLE IF NOT EXISTS donantes (
    id_donante INT AUTO_INCREMENT PRIMARY KEY,
    tipo_donante VARCHAR(20) NOT NULL,
    nombre VARCHAR(150) NOT NULL,
    cif_nif VARCHAR(20) NULL,
    contacto_nombre VARCHAR(120) NULL,
    telefono VARCHAR(30) NULL,
    email VARCHAR(120) NULL,
    direccion VARCHAR(200) NULL,
    id_zona INT NULL,
    acuerdo VARCHAR(50) NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_alta DATE NOT NULL,
    observaciones TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_donantes_cif_nif UNIQUE (cif_nif),
    CONSTRAINT chk_donantes_tipo
        CHECK (tipo_donante IN ('supermercado', 'comercio', 'particular', 'instituto')),
    CONSTRAINT chk_donantes_acuerdo
        CHECK (acuerdo IS NULL OR acuerdo IN ('convenio', 'mensual', 'puntual')),
    CONSTRAINT fk_donantes_zonas
        FOREIGN KEY (id_zona)
        REFERENCES zonas (id_zona)
        ON DELETE SET NULL
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 4. PRODUCTOS
-- ============================================================
CREATE TABLE IF NOT EXISTS productos (
    id_producto INT AUTO_INCREMENT PRIMARY KEY,
    id_categoria INT NOT NULL,
    nombre VARCHAR(150) NOT NULL,
    unidad_medida VARCHAR(10) NOT NULL,
    vida_util_dias INT NULL,
    perecedero BOOLEAN NOT NULL DEFAULT TRUE,
    alergenos TEXT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_productos_nombre_unidad UNIQUE (nombre, unidad_medida),
    CONSTRAINT chk_productos_unidad
        CHECK (unidad_medida IN ('kg', 'L', 'ud')),
    CONSTRAINT chk_productos_vida
        CHECK (vida_util_dias IS NULL OR vida_util_dias >= 0),
    CONSTRAINT fk_productos_categorias
        FOREIGN KEY (id_categoria)
        REFERENCES categorias_producto (id_categoria)
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 5. FAMILIAS
-- ============================================================
CREATE TABLE IF NOT EXISTS familias (
    id_familia INT AUTO_INCREMENT PRIMARY KEY,
    codigo_anonimo VARCHAR(20) NOT NULL,
    nombre_tutor VARCHAR(120) NULL,
    num_adultos INT NULL,
    num_menores INT NULL,
    id_zona INT NOT NULL,
    prioridad VARCHAR(10) NULL,
    alergias TEXT NULL,
    dietas TEXT NULL,
    situacion_social TEXT NULL,
    fecha_alta DATE NOT NULL,
    activa BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_familias_codigo UNIQUE (codigo_anonimo),
    CONSTRAINT chk_familias_codigo
        CHECK (codigo_anonimo REGEXP '^FAM-[0-9]{4}$'),
    CONSTRAINT chk_familias_prioridad
        CHECK (prioridad IS NULL OR prioridad IN ('alta', 'media', 'baja')),
    CONSTRAINT chk_familias_num
        CHECK (
            (num_adultos IS NULL OR num_adultos >= 0)
            AND (num_menores IS NULL OR num_menores >= 0)
        ),
    CONSTRAINT fk_familias_zonas
        FOREIGN KEY (id_zona)
        REFERENCES zonas (id_zona)
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 6. VOLUNTARIOS
-- ============================================================
CREATE TABLE IF NOT EXISTS voluntarios (
    id_voluntario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(120) NOT NULL,
    telefono VARCHAR(30) NULL,
    email VARCHAR(120) NULL,
    id_zona INT NULL,
    disponibilidad VARCHAR(100) NULL,
    habilidades VARCHAR(150) NULL,
    tiene_vehiculo BOOLEAN NOT NULL DEFAULT FALSE,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_alta DATE NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_voluntarios_zonas
        FOREIGN KEY (id_zona)
        REFERENCES zonas (id_zona)
        ON DELETE SET NULL
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 7. DONACIONES
-- ============================================================
CREATE TABLE IF NOT EXISTS donaciones (
    id_donacion INT AUTO_INCREMENT PRIMARY KEY,
    id_donante INT NOT NULL,
    fecha DATE NOT NULL,
    canal VARCHAR(20) NULL,
    id_zona INT NULL,
    valor_estimado DECIMAL(10,2) NULL,
    estado VARCHAR(20) NOT NULL,
    observaciones TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_donaciones_canal
        CHECK (canal IS NULL OR canal IN ('recogida', 'entrega_en_donante', 'online')),
    CONSTRAINT chk_donaciones_estado
        CHECK (estado IN ('registrada', 'recibida', 'cancelada')),
    CONSTRAINT chk_donaciones_valor
        CHECK (valor_estimado IS NULL OR valor_estimado >= 0),
    CONSTRAINT fk_donaciones_donante
        FOREIGN KEY (id_donante)
        REFERENCES donantes (id_donante)
        ON UPDATE CASCADE,
    CONSTRAINT fk_donaciones_zonas
        FOREIGN KEY (id_zona)
        REFERENCES zonas (id_zona)
        ON DELETE SET NULL
        ON UPDATE CASCADE,
    INDEX idx_donaciones_fecha (fecha),
    INDEX idx_donaciones_fecha_donante (fecha, id_donante)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 8. DETALLE_DONACION
-- ============================================================
CREATE TABLE IF NOT EXISTS detalle_donacion (
    id_detalle_donacion INT AUTO_INCREMENT PRIMARY KEY,
    id_donacion INT NOT NULL,
    id_producto INT NOT NULL,
    cantidad DECIMAL(10,2) NOT NULL,
    unidad VARCHAR(10) NOT NULL,
    precio_estimado DECIMAL(10,2) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_detalle_donacion_cantidad
        CHECK (cantidad > 0),
    CONSTRAINT chk_detalle_donacion_unidad
        CHECK (unidad IN ('kg', 'L', 'ud')),
    CONSTRAINT chk_detalle_donacion_precio
        CHECK (precio_estimado IS NULL OR precio_estimado >= 0),
    CONSTRAINT fk_detalle_donacion_donacion
        FOREIGN KEY (id_donacion)
        REFERENCES donaciones (id_donacion)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_detalle_donacion_producto
        FOREIGN KEY (id_producto)
        REFERENCES productos (id_producto)
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 9. LOTES
-- ============================================================
CREATE TABLE IF NOT EXISTS lotes (
    id_lote INT AUTO_INCREMENT PRIMARY KEY,
    id_detalle_donacion INT NOT NULL,
    codigo_lote VARCHAR(40) NOT NULL,
    cantidad_inicial DECIMAL(10,2) NOT NULL,
    cantidad_disponible DECIMAL(10,2) NOT NULL,
    fecha_entrada DATE NOT NULL,
    fecha_caducidad DATE NOT NULL,
    temperatura DECIMAL(5,2) NULL,
    estado VARCHAR(20) NOT NULL,
    ubicacion VARCHAR(80) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_lotes_codigo UNIQUE (codigo_lote),
    CONSTRAINT chk_lotes_codigo
        CHECK (codigo_lote REGEXP '^LOTE-[0-9]{4}-[0-9]{4}-[0-9]{2}$'),
    CONSTRAINT chk_lotes_cantidad
        CHECK (
            cantidad_inicial > 0
            AND cantidad_disponible >= 0
            AND cantidad_disponible <= cantidad_inicial
        ),
    CONSTRAINT chk_lotes_fechas
        CHECK (fecha_caducidad >= fecha_entrada),
    CONSTRAINT chk_lotes_temperatura
        CHECK (temperatura IS NULL OR temperatura BETWEEN -30 AND 30),
    CONSTRAINT chk_lotes_estado
        CHECK (estado IN ('disponible', 'reservado', 'entregado', 'caducado', 'merma')),
    CONSTRAINT fk_lotes_detalle_donacion
        FOREIGN KEY (id_detalle_donacion)
        REFERENCES detalle_donacion (id_detalle_donacion)
        ON UPDATE CASCADE,
    INDEX idx_lotes_caducidad_estado (fecha_caducidad, estado)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 10. RUTAS
-- ============================================================
CREATE TABLE IF NOT EXISTS rutas (
    id_ruta INT AUTO_INCREMENT PRIMARY KEY,
    fecha DATE NOT NULL,
    id_voluntario INT NOT NULL,
    vehiculo VARCHAR(40) NULL,
    km_estimados DECIMAL(8,2) NULL,
    km_reales DECIMAL(8,2) NULL,
    hora_inicio TIME NULL,
    hora_fin TIME NULL,
    estado VARCHAR(20) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_rutas_estado
        CHECK (estado IN ('planificada', 'en_curso', 'completada', 'cancelada')),
    CONSTRAINT chk_rutas_km
        CHECK (
            (km_estimados IS NULL OR km_estimados >= 0)
            AND (km_reales IS NULL OR km_reales >= 0)
        ),
    CONSTRAINT chk_rutas_horas
        CHECK (hora_inicio IS NULL OR hora_fin IS NULL OR hora_fin >= hora_inicio),
    CONSTRAINT fk_rutas_voluntarios
        FOREIGN KEY (id_voluntario)
        REFERENCES voluntarios (id_voluntario)
        ON UPDATE CASCADE,
    INDEX idx_rutas_fecha (fecha)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 11. ENTREGAS
-- ============================================================
CREATE TABLE IF NOT EXISTS entregas (
    id_entrega INT AUTO_INCREMENT PRIMARY KEY,
    id_familia INT NOT NULL,
    fecha_entrega DATE NULL,
    estado VARCHAR(20) NOT NULL,
    observaciones TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_entregas_estado
        CHECK (estado IN ('planificada', 'en_ruta', 'entregada', 'fallida')),
    CONSTRAINT fk_entregas_familias
        FOREIGN KEY (id_familia)
        REFERENCES familias (id_familia)
        ON UPDATE CASCADE,
    INDEX idx_entregas_fecha_familia (fecha_entrega, id_familia)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 12. PARADAS_RUTA
-- ============================================================
CREATE TABLE IF NOT EXISTS paradas_ruta (
    id_parada INT AUTO_INCREMENT PRIMARY KEY,
    id_ruta INT NOT NULL,
    id_entrega INT NOT NULL,
    orden INT NOT NULL,
    hora_estimada TIME NULL,
    hora_real TIME NULL,
    estado VARCHAR(20) NOT NULL,
    observaciones TEXT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_paradas_ruta_entrega UNIQUE (id_entrega),
    CONSTRAINT uq_paradas_ruta_orden UNIQUE (id_ruta, orden),
    CONSTRAINT chk_paradas_ruta_orden CHECK (orden > 0),
    CONSTRAINT chk_paradas_ruta_estado
        CHECK (estado IN ('pendiente', 'entregada', 'fallida')),
    CONSTRAINT fk_paradas_ruta_rutas
        FOREIGN KEY (id_ruta)
        REFERENCES rutas (id_ruta)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_paradas_ruta_entregas
        FOREIGN KEY (id_entrega)
        REFERENCES entregas (id_entrega)
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 13. DETALLE_ENTREGA
-- ============================================================
CREATE TABLE IF NOT EXISTS detalle_entrega (
    id_detalle_entrega INT AUTO_INCREMENT PRIMARY KEY,
    id_entrega INT NOT NULL,
    id_lote INT NOT NULL,
    cantidad DECIMAL(10,2) NOT NULL,
    unidad VARCHAR(10) NOT NULL,
    estado VARCHAR(20) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_detalle_entrega_lote UNIQUE (id_entrega, id_lote),
    CONSTRAINT chk_detalle_entrega_cantidad CHECK (cantidad > 0),
    CONSTRAINT chk_detalle_entrega_unidad
        CHECK (unidad IN ('kg', 'L', 'ud')),
    CONSTRAINT chk_detalle_entrega_estado
        CHECK (estado IN ('entregado', 'devuelto', 'merma')),
    CONSTRAINT fk_detalle_entrega_entregas
        FOREIGN KEY (id_entrega)
        REFERENCES entregas (id_entrega)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_detalle_entrega_lotes
        FOREIGN KEY (id_lote)
        REFERENCES lotes (id_lote)
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- 14. ALERTAS
-- ============================================================
CREATE TABLE IF NOT EXISTS alertas (
    id_alerta INT AUTO_INCREMENT PRIMARY KEY,
    tipo VARCHAR(30) NOT NULL,
    id_lote INT NULL,
    id_ruta INT NULL,
    id_entrega INT NULL,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    nivel VARCHAR(10) NOT NULL,
    estado VARCHAR(20) NOT NULL,
    descripcion TEXT NULL,
    id_voluntario INT NULL,
    fecha_resolucion TIMESTAMP NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT chk_alertas_tipo
        CHECK (tipo IN ('caducidad', 'stock_bajo', 'ruta_retrasada', 'incidencia')),
    CONSTRAINT chk_alertas_nivel
        CHECK (nivel IN ('info', 'aviso', 'critica')),
    CONSTRAINT chk_alertas_estado
        CHECK (estado IN ('abierta', 'en_proceso', 'resuelta')),
    CONSTRAINT chk_alertas_referencia
        CHECK (id_lote IS NOT NULL OR id_ruta IS NOT NULL OR id_entrega IS NOT NULL),
    CONSTRAINT chk_alertas_resolucion
        CHECK (fecha_resolucion IS NULL OR fecha_resolucion >= fecha),
    CONSTRAINT fk_alertas_lotes
        FOREIGN KEY (id_lote)
        REFERENCES lotes (id_lote),
    CONSTRAINT fk_alertas_rutas
        FOREIGN KEY (id_ruta)
        REFERENCES rutas (id_ruta),
    CONSTRAINT fk_alertas_entregas
        FOREIGN KEY (id_entrega)
        REFERENCES entregas (id_entrega),
    CONSTRAINT fk_alertas_voluntarios
        FOREIGN KEY (id_voluntario)
        REFERENCES voluntarios (id_voluntario),
    INDEX idx_alertas_estado_nivel_fecha (estado, nivel, fecha)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
