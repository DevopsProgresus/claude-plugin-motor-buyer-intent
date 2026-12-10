# Changelog

## 0.4.0
- Modo personal: lo envia el vendedor desde su cuenta; con persona conocida y telefono, el primer toque es una llamada con guion de apertura.
- El aviso aclara que el modo de contacto es una recomendacion que ventas puede cambiar.
- Toques con `ejecutor`, `contexto_previo` y `registro`; el validador exige ejecutor vendedor en modo personal, llamadas y LinkedIn, y contexto previo desde el toque 2 en modo personal.

## 0.3.0
- Convenciones del puntaje documentadas: que mide cada componente y que significa cada categoria.
- Señales definidas (servicios o precios, Visitor Intent, tres o mas personas, visitas en dos o mas dias) y `contar_senales`; dos o mas piden modo personal.
- El primer aviso a ventas lleva un resumen basico por cuenta (`resumen_basico`), sin datos de personas. La ficha completa se hace solo para cuentas aprobadas por ventas.

## 0.2.0 (2026-12-10)
- Avisos obligatorios al area comercial: catalogo de 12 puntos de intervencion, contrato `aviso-ventas`, `avisos.py` (destinatario, plazos, recordatorio, escalamiento, manifiesto) y bloque `ventas` en `destinos.json`.
- El validador exige `aviso_id` en las puertas de ventas del estado de la corrida y en las cuentas con dueño en el CRM que pasan a trabajo.
- Los avisos internos se envian por defecto, tambien en corridas programadas. Los dirigidos a direcciones externas esperan a Cristian. Nunca se avisa por esta via a personas de la empresa prospecto.
- 27 pruebas.

## 0.1.0 (2026-12-10)
Primera version, fase 1.
- Siete skills: nucleo, entrada-semanal, ficha-de-cuenta, copy-de-toques, operacion-hubspot-bi, informe-de-ciclo y orquestador.
- Almacenamiento anclado a una unidad compartida de Drive con protocolo de unidad activa y `destinos.json`.
- Ocho esquemas JSON y validador con reglas de negocio (cupo, solo prospectos, politica de contacto, aprobacion y fuente oficial en HubSpot).
- Metodologia v3: triaje, puntaje de 0 a 7, modos personal y secuencia, via rapida de 48 horas.
- 16 pruebas del nucleo.
