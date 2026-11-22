-- =====================================================================
-- VulneraTrack — Esquema de base de datos para MySQL 8.x
-- Sistema web de gestión y mitigación de vulnerabilidades
-- UAEM - FCAeI · Ingeniería de Software
-- =====================================================================
-- Uso:
--   mysql -u root -p < database/schema_mysql.sql
--   mysql -u root -p vulneratrack < database/seed_mysql.sql
-- =====================================================================

DROP DATABASE IF EXISTS vulneratrack;
CREATE DATABASE vulneratrack CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE vulneratrack;

-- Usuario de aplicación.
-- IMPORTANTE: reemplace CAMBIAR_ESTA_PASSWORD por una contraseña segura ANTES de ejecutar
-- y use esa misma contraseña en DATABASE_URL (archivo .env). No suba la contraseña real al repositorio.
CREATE USER IF NOT EXISTS 'vt_user'@'localhost' IDENTIFIED BY 'CAMBIAR_ESTA_PASSWORD';
GRANT SELECT, INSERT, UPDATE, DELETE ON vulneratrack.* TO 'vt_user'@'localhost';
FLUSH PRIVILEGES;

-- ---------------------------------------------------------------------
-- 1. usuarios (RBAC)
-- ---------------------------------------------------------------------
CREATE TABLE usuarios (
    id_usuario       INT AUTO_INCREMENT PRIMARY KEY,
    nombre_completo  VARCHAR(120) NOT NULL,
    email            VARCHAR(120) NOT NULL,
    password_hash    VARCHAR(255) NOT NULL,
    rol              VARCHAR(20)  NOT NULL,
    fecha_creacion   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_usuarios_email UNIQUE (email),
    CONSTRAINT ck_usuarios_rol CHECK (rol IN ('Administrador','Analista','Tecnico','CISO','Auditor'))
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 2. activos (inventario)
-- ---------------------------------------------------------------------
CREATE TABLE activos (
    id_activo          INT AUTO_INCREMENT PRIMARY KEY,
    nombre_host        VARCHAR(100) NOT NULL,
    direccion_ip       VARCHAR(45)  NOT NULL,
    sistema_operativo  VARCHAR(100) NOT NULL,
    criticidad         VARCHAR(10)  NOT NULL,
    fecha_registro     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_activos_ip UNIQUE (direccion_ip),
    CONSTRAINT ck_activos_criticidad CHECK (criticidad IN ('Baja','Media','Alta','Critica'))
) ENGINE=InnoDB;
CREATE INDEX ix_activos_nombre_host ON activos (nombre_host);

-- ---------------------------------------------------------------------
-- 3. vulnerabilidades (catálogo CVE)
-- ---------------------------------------------------------------------
CREATE TABLE vulnerabilidades (
    id_vulnerabilidad  INT AUTO_INCREMENT PRIMARY KEY,
    codigo_cve         VARCHAR(20)  NOT NULL,
    titulo             VARCHAR(200) NOT NULL,
    descripcion        TEXT,
    puntaje_cvss       DECIMAL(3,1) NOT NULL,
    nivel_severidad    VARCHAR(10)  NOT NULL,
    CONSTRAINT uq_vuln_cve UNIQUE (codigo_cve),
    CONSTRAINT ck_vuln_cvss CHECK (puntaje_cvss >= 0.0 AND puntaje_cvss <= 10.0),
    CONSTRAINT ck_vuln_severidad CHECK (nivel_severidad IN ('Ninguna','Baja','Media','Alta','Critica'))
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- 4. tickets_remediacion
-- ---------------------------------------------------------------------
CREATE TABLE tickets_remediacion (
    id_ticket            INT AUTO_INCREMENT PRIMARY KEY,
    id_activo            INT NOT NULL,
    id_vulnerabilidad    INT NOT NULL,
    id_tecnico_asignado  INT NULL,
    estado               VARCHAR(20) NOT NULL DEFAULT 'Abierta',
    fecha_creacion       DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_limite         DATE        NULL,
    fecha_cierre         DATETIME    NULL COMMENT 'Se llena al pasar a Verificada/Riesgo Aceptado (MTTR)',
    CONSTRAINT fk_ticket_activo FOREIGN KEY (id_activo) REFERENCES activos (id_activo) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_ticket_vuln FOREIGN KEY (id_vulnerabilidad) REFERENCES vulnerabilidades (id_vulnerabilidad) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_ticket_tecnico FOREIGN KEY (id_tecnico_asignado) REFERENCES usuarios (id_usuario) ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT ck_tickets_estado CHECK (estado IN ('Abierta','En Analisis','En Remediacion','Mitigada','Verificada','Riesgo Aceptado'))
) ENGINE=InnoDB;
CREATE INDEX ix_tickets_estado ON tickets_remediacion (estado);
CREATE INDEX ix_tickets_activo ON tickets_remediacion (id_activo);
CREATE INDEX ix_tickets_vuln ON tickets_remediacion (id_vulnerabilidad);
CREATE INDEX ix_tickets_tecnico ON tickets_remediacion (id_tecnico_asignado);

-- ---------------------------------------------------------------------
-- 5. auditoria_tickets (historial de cambios de estado)
-- ---------------------------------------------------------------------
CREATE TABLE auditoria_tickets (
    id_auditoria     INT AUTO_INCREMENT PRIMARY KEY,
    id_ticket        INT NOT NULL,
    id_usuario       INT NOT NULL,
    estado_anterior  VARCHAR(20) NULL,
    estado_nuevo     VARCHAR(20) NOT NULL,
    notas            TEXT,
    fecha_registro   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_aud_ticket FOREIGN KEY (id_ticket) REFERENCES tickets_remediacion (id_ticket) ON DELETE CASCADE,
    CONSTRAINT fk_aud_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios (id_usuario) ON DELETE RESTRICT
) ENGINE=InnoDB;
CREATE INDEX ix_aud_ticket ON auditoria_tickets (id_ticket);
CREATE INDEX ix_aud_fecha ON auditoria_tickets (fecha_registro);

-- ---------------------------------------------------------------------
-- 6. bitacora_eventos (RNF-04: bitácora general del sistema)
--    Complementa auditoria_tickets con login, altas, exportaciones, etc.
-- ---------------------------------------------------------------------
CREATE TABLE bitacora_eventos (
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
