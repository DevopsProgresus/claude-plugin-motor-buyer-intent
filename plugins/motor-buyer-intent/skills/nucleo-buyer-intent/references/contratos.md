# Contratos JSON

Cada pieza de trabajo es un archivo JSON con esquema en `references/esquemas/` y se valida con
`scripts/valida_contrato.py <tipo> <archivo>`. Ninguna skill pasa su salida a la siguiente sin validar.

| Contrato | Lo escribe | Carpeta en Drive | Regla de negocio que el esquema no expresa |
|---|---|---|---|
| `destinos` | persona, una vez por unidad | `00-sistema` | privadas deben existir; sin valores COMPLETAR |
| `lista-semana` | entrada-semanal y resolucion-de-contacto | `01-listas-semana` | hasta el cupo; solo prospectos a trabajo; confianza baja no avanza; cada cuenta a trabajo con contacto resuelto; si no es `con_contacto`, con aviso `contacto-pendiente`; sin nombres de personas |
| `ficha-cuenta` | ficha-de-cuenta | `02-fichas` | cada hecho con fuente; necesidad sin pagina visitada es hipotesis debil |
| `contactos` | resolucion-de-contacto y ficha-de-cuenta | `07-privado` | maximo 3 por cuenta; decisor o influenciador con fuente; canal correo o llamada solo con el dato verificado, nunca adivinado; tres estados de resolucion (con_contacto, candidato_sin_canal, sin_contacto_localizado); sin dominio confirmado no se asignan personas; sin contacto exige motivo y dos fuentes consultadas; correos genericos rechazados; quien pidio baja queda con no_contactar |
| `plan-toques` | copy-de-toques | `03-toques` | toque aprobado exige revision legal confirmada y aprobaciones; LinkedIn solo manual; modo personal no va a secuencia automatica |
| `plan-hubspot` | operacion-hubspot-bi | `04-plan-hubspot` | objeto creado exige fuente de documentacion oficial y aprobacion |
| `estado-corrida` | orquestador | `06-estado` | cada paso con estado; los bloqueos llevan titulo completo |
| `aviso-ventas` | cada skill en un punto de intervencion | `06-estado` | sin correos ni telefonos de personas del prospecto y sin sus nombres en lo que se guarda; respuesta recibida exige decision y fecha; destinatario declarado |
| `informe-ciclo` | informe-de-ciclo | `05-informes` | pendientes con titulo completo y decision pedida |

Los nombres de archivo llevan fecha y cuenta: `lista-semana-2026-12-14.json`, `ficha-<cuenta_id>.json`,
`toques-<cuenta_id>.json`, `corrida-<fecha>-<tipo>.json`.
