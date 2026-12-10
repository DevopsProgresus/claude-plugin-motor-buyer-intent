# Changelog

## 0.5.0
- Nueva skill `resolucion-de-contacto`: busca decisores o jefes de area de cada cuenta a trabajo en el CRM por dominio y en fuentes abiertas, deja un contacto sugerido con cargo, canales y fuente, o declara el motivo si no aparece nadie. LinkedIn solo manual: el plugin arma el enlace de busqueda y una persona lo abre.
- `scripts/contactos.py`: roles objetivo por tamaño y necesidad, enlace de busqueda, texto del contacto sugerido y depuracion de datos de personas.
- Contrato `contactos` con `resolucion`, `tipo`, canales verificables y `verificacion` (un correo adivinado no se guarda); la lista de la semana lleva el estado del contacto de cada cuenta, sin nombres.
- El validador exige que toda cuenta a trabajo tenga contacto resuelto o el aviso `contacto-pendiente` (punto 13 del catalogo). Los avisos rechazan correos y telefonos; los nombres viajan solo en el mensaje enviado, no en el aviso guardado en `06-estado`.
- Piloto con 5 cuentas (solo nombre y fuentes abiertas): 1 candidato con nombre, cargo y fuente, sin canal directo; 0 correos de decisores; 2 empresas no identificables por nombre. Corregido a partir de ahi: estado `candidato_sin_canal`, `dominio_confirmado` obligatorio y rechazo de correos genericos (clientes@, info@).
- 54 pruebas.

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
