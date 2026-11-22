-- Reversión (rollback) de la migración V1.0.0. Elimina datos de bitácora: respalde antes.
USE vulneratrack;
DROP TABLE IF EXISTS bitacora_eventos;
ALTER TABLE tickets_remediacion DROP COLUMN fecha_cierre;
DELETE FROM version_esquema WHERE version = '1.0.0';
