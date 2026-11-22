-- VulneraTrack — datos semilla para MySQL (generado por generar_seed_mysql.py)
-- Contraseñas (hash werkzeug/scrypt): ver README. Ej.: admin@vulneratrack.local / Admin123!
USE vulneratrack;
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE usuarios;
TRUNCATE TABLE activos;
TRUNCATE TABLE vulnerabilidades;
TRUNCATE TABLE tickets_remediacion;
TRUNCATE TABLE auditoria_tickets;
TRUNCATE TABLE bitacora_eventos;
SET FOREIGN_KEY_CHECKS = 1;

-- usuarios (6 filas)
INSERT INTO usuarios (id_usuario, nombre_completo, email, password_hash, rol, fecha_creacion) VALUES (1, 'Ana Martínez', 'admin@vulneratrack.local', 'scrypt:32768:8:1$oBAmIbHtiFSbeiGA$a6d97286e5a6c3f1ec6c484aff9911e1265ef592594b0ac225f51edeebe2bedf39fa86962e3fd0874912400336259be9ab3f4f530ec57915984b2259fce60941', 'Administrador', '2026-09-23 03:14:18.443062');
INSERT INTO usuarios (id_usuario, nombre_completo, email, password_hash, rol, fecha_creacion) VALUES (2, 'Luis Hernández', 'analista@vulneratrack.local', 'scrypt:32768:8:1$ObQHXfTSUJLqX6vD$960bdc53946be35db4651a60028c28dc7c3370725742154074be9857d1b1ebfb0fd4d68c1d5cc6abfe97ec3649ab323d4f6324c467982629b8e10701e3ee5e3a', 'Analista', '2026-09-23 03:14:18.443062');
INSERT INTO usuarios (id_usuario, nombre_completo, email, password_hash, rol, fecha_creacion) VALUES (3, 'Carlos Cardoso', 'tecnico@vulneratrack.local', 'scrypt:32768:8:1$hX8fwgtSmTnFEkBW$ef031f77686f955741efd71af73e14c139563ab3f5db684184645cec7ca5d2721ad7ebde3210edc46876fab743725c01f745204a8cd972112205707dbe726f46', 'Tecnico', '2026-09-23 03:14:18.443062');
INSERT INTO usuarios (id_usuario, nombre_completo, email, password_hash, rol, fecha_creacion) VALUES (4, 'María López', 'tecnico2@vulneratrack.local', 'scrypt:32768:8:1$S1f5f9FoAnyV5kjz$f71529e87f33a925f16a653524342430f220297096c776def762be2a95101e15e5bad5c0e3cbd62839d4b75cad0ab94023f554f6e324318d54e505137d2b9786', 'Tecnico', '2026-09-23 03:14:18.443062');
INSERT INTO usuarios (id_usuario, nombre_completo, email, password_hash, rol, fecha_creacion) VALUES (5, 'Oficial CISO', 'ciso@vulneratrack.local', 'scrypt:32768:8:1$oMOQnWmcPQwsoN9O$3f666f9b02bd04c37c1df9460643037181c62fa095ebba0308d72422370e24c153cf073aab64de5c3f92ae87a2f5e8a34db71bfffa1d1d25c9cf88b98e86d45f', 'CISO', '2026-09-23 03:14:18.443062');
INSERT INTO usuarios (id_usuario, nombre_completo, email, password_hash, rol, fecha_creacion) VALUES (6, 'Jorge Ramírez', 'auditor@vulneratrack.local', 'scrypt:32768:8:1$Iq7jgzDZNJb9YVsc$d8f555295fdec23cf603e79c3425c41e185260555ef745d91feb82239c0cbf5ed7a1df0a6d69035a37a0eda707ec4c77b20230830074c3f14301df574b9bd93a', 'Auditor', '2026-09-23 03:14:18.443062');

-- activos (8 filas)
INSERT INTO activos (id_activo, nombre_host, direccion_ip, sistema_operativo, criticidad, fecha_registro) VALUES (1, 'srv-db-01', '192.168.1.10', 'Linux Ubuntu 22.04', 'Critica', '2026-10-03 03:14:18.443062');
INSERT INTO activos (id_activo, nombre_host, direccion_ip, sistema_operativo, criticidad, fecha_registro) VALUES (2, 'srv-web-01', '192.168.1.20', 'Windows Server 2019', 'Alta', '2026-10-04 03:14:18.443062');
INSERT INTO activos (id_activo, nombre_host, direccion_ip, sistema_operativo, criticidad, fecha_registro) VALUES (3, 'pc-admin-01', '192.168.1.30', 'Windows 11', 'Media', '2026-10-05 03:14:18.443062');
INSERT INTO activos (id_activo, nombre_host, direccion_ip, sistema_operativo, criticidad, fecha_registro) VALUES (4, 'lap-ventas-01', '192.168.1.40', 'Windows 10', 'Baja', '2026-10-06 03:14:18.443062');
INSERT INTO activos (id_activo, nombre_host, direccion_ip, sistema_operativo, criticidad, fecha_registro) VALUES (5, 'srv-app-01', '192.168.1.50', 'Linux CentOS 8', 'Alta', '2026-10-07 03:14:18.443062');
INSERT INTO activos (id_activo, nombre_host, direccion_ip, sistema_operativo, criticidad, fecha_registro) VALUES (6, 'fw-perimetral', '192.168.1.1', 'FortiOS 7.2', 'Critica', '2026-10-08 03:14:18.443062');
INSERT INTO activos (id_activo, nombre_host, direccion_ip, sistema_operativo, criticidad, fecha_registro) VALUES (7, 'srv-correo-01', '192.168.1.60', 'Linux Ubuntu 20.04', 'Media', '2026-10-09 03:14:18.443062');
INSERT INTO activos (id_activo, nombre_host, direccion_ip, sistema_operativo, criticidad, fecha_registro) VALUES (8, 'srv-backup-01', '192.168.1.70', 'Debian 12', 'Alta', '2026-10-10 03:14:18.443062');

-- vulnerabilidades (12 filas)
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (1, 'CVE-2021-44228', 'Apache Log4j2 - ejecución remota de código (Log4Shell)', 'JNDI lookup en mensajes de log permite RCE.', 10, 'Critica');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (2, 'CVE-2019-0708', 'Remote Desktop Services - RCE (BlueKeep)', 'Ejecución remota sin autenticación vía RDP.', 9.8, 'Critica');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (3, 'CVE-2021-34527', 'Windows Print Spooler - RCE (PrintNightmare)', 'Escalamiento y ejecución remota en el servicio de impresión.', 8.8, 'Alta');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (4, 'CVE-2022-0847', 'Linux kernel - escalamiento de privilegios (Dirty Pipe)', 'Sobrescritura de archivos de solo lectura.', 7.8, 'Alta');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (5, 'CVE-2014-0160', 'OpenSSL - fuga de memoria (Heartbleed)', 'Lectura de memoria del proceso vía extensión heartbeat.', 7.5, 'Alta');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (6, 'CVE-2026-1234', 'Servidor de aplicaciones - inyección SQL en módulo de reportes', 'Parámetro sin sanitizar en endpoint /export.', 8.1, 'Alta');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (7, 'CVE-2026-5678', 'Motor de base de datos - credenciales por defecto', 'Cuenta de servicio con contraseña de fábrica.', 7.2, 'Alta');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (8, 'CVE-2026-0001', 'Servidor web - cabecera HSTS ausente', 'No se fuerza HTTPS en el navegador.', 5.3, 'Media');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (9, 'CVE-2026-9999', 'Firewall - TLS 1.0 habilitado en consola', 'Protocolos obsoletos permitidos.', 5.9, 'Media');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (10, 'CVE-2026-0002', 'Equipo de usuario - divulgación de versión de SMB', 'Banner revela versión del servicio.', 3.1, 'Baja');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (11, 'CVE-2026-8888', 'Correo - registro SPF permisivo', 'Política ~all permite suplantación parcial.', 3.7, 'Baja');
INSERT INTO vulnerabilidades (id_vulnerabilidad, codigo_cve, titulo, descripcion, puntaje_cvss, nivel_severidad) VALUES (12, 'CVE-2026-4321', 'Respaldo - cifrado débil en archivos de backup', 'Uso de algoritmo obsoleto en respaldos.', 6.5, 'Media');

-- tickets_remediacion (14 filas)
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (1, 2, 8, NULL, 'Abierta', '2026-11-20 01:14:18.443062', '2026-12-20', NULL);
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (2, 3, 10, NULL, 'Abierta', '2026-11-21 01:14:18.443062', '2027-02-19', NULL);
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (3, 1, 1, NULL, 'Abierta', '2026-11-21 01:14:18.443062', '2026-11-24', NULL);
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (4, 5, 6, NULL, 'En Analisis', '2026-11-18 01:14:18.443062', '2026-11-25', NULL);
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (5, 1, 7, NULL, 'En Analisis', '2026-11-19 01:14:18.443062', '2026-11-26', NULL);
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (6, 1, 5, 3, 'En Remediacion', '2026-11-16 01:14:18.443062', '2026-11-23', NULL);
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (7, 2, 2, 4, 'En Remediacion', '2026-11-17 01:14:18.443062', '2026-11-20', NULL);
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (8, 5, 4, 3, 'En Remediacion', '2026-11-13 01:14:18.443062', '2026-11-20', NULL);
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (9, 6, 9, 3, 'Mitigada', '2026-11-14 01:14:18.443062', '2026-12-14', NULL);
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (10, 7, 11, 4, 'Verificada', '2026-11-02 01:14:18.443062', '2027-01-31', '2026-11-02 06:44:18.443062');
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (11, 3, 3, 3, 'Verificada', '2026-11-07 01:14:18.443062', '2026-11-14', '2026-11-07 04:26:18.443062');
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (12, 8, 12, 4, 'Verificada', '2026-11-10 01:14:18.443062', '2026-12-10', '2026-11-10 05:14:18.443062');
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (13, 4, 10, NULL, 'Riesgo Aceptado', '2026-10-28 01:14:18.443062', '2027-01-26', '2026-10-28 03:14:18.443062');
INSERT INTO tickets_remediacion (id_ticket, id_activo, id_vulnerabilidad, id_tecnico_asignado, estado, fecha_creacion, fecha_limite, fecha_cierre) VALUES (14, 8, 4, NULL, 'Abierta', '2026-11-22 01:14:18.443062', '2026-11-29', NULL);

-- auditoria_tickets (39 filas)
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (1, 1, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-20 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (2, 2, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-21 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (3, 3, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-21 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (4, 4, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-18 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (5, 4, 2, 'Abierta', 'En Analisis', NULL, '2026-11-18 07:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (6, 5, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-19 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (7, 5, 2, 'Abierta', 'En Analisis', NULL, '2026-11-19 07:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (8, 6, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-16 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (9, 6, 2, 'Abierta', 'En Analisis', NULL, '2026-11-16 07:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (10, 6, 2, 'En Analisis', 'En Remediacion', NULL, '2026-11-16 13:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (11, 7, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-17 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (12, 7, 2, 'Abierta', 'En Analisis', NULL, '2026-11-17 07:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (13, 7, 2, 'En Analisis', 'En Remediacion', NULL, '2026-11-17 13:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (14, 8, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-13 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (15, 8, 2, 'Abierta', 'En Analisis', NULL, '2026-11-13 07:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (16, 8, 2, 'En Analisis', 'En Remediacion', NULL, '2026-11-13 13:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (17, 9, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-14 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (18, 9, 2, 'Abierta', 'En Analisis', NULL, '2026-11-14 07:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (19, 9, 2, 'En Analisis', 'En Remediacion', NULL, '2026-11-14 13:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (20, 9, 3, 'En Remediacion', 'Mitigada', NULL, '2026-11-14 19:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (21, 10, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-02 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (22, 10, 2, 'Abierta', 'En Analisis', NULL, '2026-11-02 02:36:48.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (23, 10, 2, 'En Analisis', 'En Remediacion', NULL, '2026-11-02 03:59:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (24, 10, 4, 'En Remediacion', 'Mitigada', NULL, '2026-11-02 05:21:48.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (25, 10, 2, 'Mitigada', 'Verificada', NULL, '2026-11-02 06:44:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (26, 11, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-07 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (27, 11, 2, 'Abierta', 'En Analisis', NULL, '2026-11-07 02:02:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (28, 11, 2, 'En Analisis', 'En Remediacion', NULL, '2026-11-07 02:50:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (29, 11, 3, 'En Remediacion', 'Mitigada', NULL, '2026-11-07 03:38:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (30, 11, 2, 'Mitigada', 'Verificada', NULL, '2026-11-07 04:26:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (31, 12, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-10 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (32, 12, 2, 'Abierta', 'En Analisis', NULL, '2026-11-10 02:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (33, 12, 2, 'En Analisis', 'En Remediacion', NULL, '2026-11-10 03:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (34, 12, 4, 'En Remediacion', 'Mitigada', NULL, '2026-11-10 04:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (35, 12, 2, 'Mitigada', 'Verificada', NULL, '2026-11-10 05:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (36, 13, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-10-28 01:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (37, 13, 2, 'Abierta', 'En Analisis', NULL, '2026-10-28 02:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (38, 13, 1, 'En Analisis', 'Riesgo Aceptado', 'Riesgo aceptado: equipo en baja programada', '2026-10-28 03:14:18.443062');
INSERT INTO auditoria_tickets (id_auditoria, id_ticket, id_usuario, estado_anterior, estado_nuevo, notas, fecha_registro) VALUES (39, 14, 2, NULL, 'Abierta', 'Hallazgo ingerido', '2026-11-22 01:14:18.443062');

-- bitacora_eventos (5 filas)
INSERT INTO bitacora_eventos (id_evento, id_usuario, usuario_txt, accion, detalle, ip_origen, fecha_registro) VALUES (1, 1, 'admin', 'Inició sesión', 'Acceso al sistema', '192.168.1.5', '2026-11-12 00:14:18.443062');
INSERT INTO bitacora_eventos (id_evento, id_usuario, usuario_txt, accion, detalle, ip_origen, fecha_registro) VALUES (2, 2, 'analista', 'Registró hallazgo', 'CVE-2026-1234 en srv-app-01', '192.168.1.23', '2026-11-18 00:14:18.443062');
INSERT INTO bitacora_eventos (id_evento, id_usuario, usuario_txt, accion, detalle, ip_origen, fecha_registro) VALUES (3, 1, 'admin', 'Cambió estado de ticket', 'Ticket #9: En Remediacion → Mitigada', '192.168.1.5', '2026-11-19 00:14:18.443062');
INSERT INTO bitacora_eventos (id_evento, id_usuario, usuario_txt, accion, detalle, ip_origen, fecha_registro) VALUES (4, 2, 'analista', 'Actualizó activo', 'A001 srv-db-01', '192.168.1.30', '2026-11-20 00:14:18.443062');
INSERT INTO bitacora_eventos (id_evento, id_usuario, usuario_txt, accion, detalle, ip_origen, fecha_registro) VALUES (5, 6, 'auditor', 'Consultó reporte', 'Reporte de riesgo', '192.168.1.50', '2026-11-21 00:14:18.443062');
