-- ============================================================
-- Datos de prueba para DataDespensa (MySQL / RDS)
-- Se ejecutan con INSERT IGNORE para poder repetir el script.
-- ============================================================

INSERT IGNORE INTO zonas
    (id_zona, nombre, distrito, codigo_postal, latitud, longitud, poblacion_estimada, activa)
VALUES
    (1, 'Centro', 'Centro', '28001', 40.416775, -3.703790, 25000, TRUE),
    (2, 'Norte', 'Chamartin', '28002', 40.450000, -3.676000, 18000, TRUE),
    (3, 'Sur', 'Vallecas', '28003', 40.380000, -3.650000, 22000, TRUE);

INSERT IGNORE INTO categorias_producto
    (id_categoria, nombre, id_categoria_padre, descripcion, activa)
VALUES
    (1, 'Alimentos secos', NULL, 'Arroz, pasta y legumbres', TRUE),
    (2, 'Lacteos', NULL, 'Leche y derivados', TRUE),
    (3, 'Frutas y verduras', NULL, 'Productos frescos', TRUE);

INSERT IGNORE INTO donantes
    (id_donante, tipo_donante, nombre, cif_nif, contacto_nombre, telefono,
     email, direccion, id_zona, acuerdo, activo, fecha_alta, observaciones)
VALUES
    (1, 'supermercado', 'Supermercado La Despensa', 'B12345678', 'Ana Lopez',
     '600111222', 'ana@ladespensa.test', 'Calle Mayor 1', 1, 'convenio',
     TRUE, CURRENT_DATE - INTERVAL 120 DAY, 'Donante habitual'),
    (2, 'comercio', 'Fruteria El Huerto', 'B87654321', 'Luis Perez',
     '600333444', 'luis@elhuerto.test', 'Calle Verde 2', 2, 'mensual',
     TRUE, CURRENT_DATE - INTERVAL 90 DAY, 'Frutas y verduras'),
    (3, 'particular', 'Maria Garcia', '12345678Z', 'Maria Garcia',
     '600555666', 'maria@example.test', 'Calle Sol 3', 3, 'puntual',
     TRUE, CURRENT_DATE - INTERVAL 30 DAY, 'Donacion puntual');

INSERT IGNORE INTO productos
    (id_producto, id_categoria, nombre, unidad_medida, vida_util_dias,
     perecedero, alergenos, activo)
VALUES
    (1, 1, 'Arroz', 'kg', 365, FALSE, NULL, TRUE),
    (2, 2, 'Leche', 'L', 7, TRUE, 'Lactosa', TRUE),
    (3, 3, 'Manzanas', 'kg', 14, TRUE, NULL, TRUE),
    (4, 2, 'Yogur', 'ud', 21, TRUE, 'Lactosa', TRUE);

INSERT IGNORE INTO donaciones
    (id_donacion, id_donante, fecha, canal, id_zona, valor_estimado,
     estado, observaciones)
VALUES
    (1, 1, CURRENT_DATE - INTERVAL 15 DAY, 'recogida', 1, 150.00,
     'recibida', 'Donacion mensual'),
    (2, 2, CURRENT_DATE - INTERVAL 10 DAY, 'entrega_en_donante', 2, 80.50,
     'recibida', 'Frutas frescas'),
    (3, 3, CURRENT_DATE - INTERVAL 5 DAY, 'online', 3, 25.00,
     'registrada', 'Pendiente de recogida'),
    (4, 1, CURRENT_DATE - INTERVAL 2 DAY, 'recogida', 1, 200.00,
     'recibida', 'Lote de arroz');

INSERT IGNORE INTO detalle_donacion
    (id_detalle_donacion, id_donacion, id_producto, cantidad, unidad, precio_estimado)
VALUES
    (1, 1, 1, 30.00, 'kg', 1.20),
    (2, 1, 2, 20.00, 'L', 0.95),
    (3, 2, 3, 15.00, 'kg', 1.50),
    (4, 2, 4, 10.00, 'ud', 0.60),
    (5, 3, 1, 12.00, 'kg', 1.20),
    (6, 4, 1, 40.00, 'kg', 1.10);

INSERT IGNORE INTO lotes
    (id_lote, id_detalle_donacion, codigo_lote, cantidad_inicial,
     cantidad_disponible, fecha_entrada, fecha_caducidad, temperatura,
     estado, ubicacion)
VALUES
    (1, 1, 'LOTE-2026-0001-01', 30.00, 25.00,
     CURRENT_DATE - INTERVAL 5 DAY, CURRENT_DATE + INTERVAL 5 DAY,
     4.00, 'disponible', 'Almacen A'),
    (2, 2, 'LOTE-2026-0001-02', 20.00, 12.00,
     CURRENT_DATE - INTERVAL 3 DAY, CURRENT_DATE + INTERVAL 12 DAY,
     4.00, 'disponible', 'Camara B'),
    (3, 3, 'LOTE-2026-0001-03', 15.00, 8.00,
     CURRENT_DATE - INTERVAL 2 DAY, CURRENT_DATE + INTERVAL 3 DAY,
     6.00, 'reservado', 'Almacen A'),
    (4, 4, 'LOTE-2026-0001-04', 10.00, 0.00,
     CURRENT_DATE - INTERVAL 30 DAY, CURRENT_DATE - INTERVAL 1 DAY,
     4.00, 'caducado', 'Almacen C');
