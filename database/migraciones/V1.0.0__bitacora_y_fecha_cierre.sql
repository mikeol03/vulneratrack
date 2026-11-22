-- =====================================================================
-- Migración V1.0.0 — de la arquitectura original (5 tablas) a la versión 1.0.0
-- Aplica SOLO a bases MySQL creadas con el diseño inicial (sin bitácora ni fecha_cierre).
-- Las instalaciones nuevas no la necesitan: schema_mysql.sql ya incluye estos cambios.
--   mysql -u root -p vulneratrack < database/migraciones/V1.0.0__bitacora_y_fecha_cierre.sql
-- Respalde la base ANTES de aplicarla (python scripts/respaldo.py).
-- =====================================================================
USE vulneratrack;

-- Tabla de control de versiones del esquema
CREATE TABLE IF NOT EXISTS version_esquema (
    version      VARCHAR(20)  PRIMARY KEY,
    descripcion  VARCHAR(200) NOT NULL,
    aplicada_en  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 1) fecha_cierre para el cálculo de MTTR (RF-07)
ALTER TABLE tickets_remediacion
    ADD COLUMN fecha_cierre DATETIME NULL
    COMMENT 'Se llena al pasar a Verificada/Riesgo Aceptado (MTTR)';

-- 2) bitácora general del sistema (RNF-04)
CREATE TABLE IF NOT EXISTS bitacora_eventos (
    id_evento       INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario      INT NULL,
    usuario_txt     VARCHAR(120) NOT NULL,
    accion          VARCHAR(80)  NOT NULL,
    detalle         VARCHAR(255),
    ip_origen       VARCHAR(45),
    fecha_registro  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bit_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios (id_usuario) ON DELETE SET NULL
) ENGINE=InnoDB;
CREATE INDEX ix_bit_fecha ON bitacora_eventos (fecha_registro);
CREATE INDEX ix_bit_usuario ON bitacora_eventos (id_usuario);

INSERT INTO version_esquema (version, descripcion)
VALUES ('1.0.0', 'Agrega bitacora_eventos y tickets_remediacion.fecha_cierre');
