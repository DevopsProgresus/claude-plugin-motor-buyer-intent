# Avisos a ventas

**Regla.** En todo punto donde el area comercial interviene o verifica, la skill genera un aviso directo a la persona
de ventas responsable y la corrida no sigue con esa cuenta hasta tener su respuesta. Lo definio Cristian: los avisos se
envian por defecto.

## Quien recibe
- Los roles viven en `destinos.json`, bloque `ventas` (en `00-sistema`, dato interno que no se copia a otras carpetas):
  `coordinador_ventas`, `soporte`, `responsable_enlace_descubrimiento` y `escalamiento`.
- `dueno_cuenta` sale del dueño de la empresa en el CRM de HubSpot (`search_owners`). Si la cuenta no tiene dueño, el
  aviso va al coordinador de ventas.
- El correo nunca se adivina. Si el rol no esta declarado, el aviso queda `sin_contacto` y se le informa a Cristian.

## Que se envia y a quien
- Solo se envian automaticamente avisos a personas del dominio interno declarado en `ventas.dominio_interno`.
- Un aviso a una direccion externa queda `con_aprobacion` y espera el visto bueno de Cristian.
- Nunca se avisa por esta via a personas de la empresa prospecto. El plugin no les envia nada.
- El aviso lleva el titulo completo de lo que se pide, la cuenta, un resumen sin datos de personas del prospecto, el
  enlace a la ficha en Drive y el plazo. Si el texto trae un correo, el validador lo rechaza.

## Flujo
1. La skill llama `avisos.crear_aviso(punto, destinos, cuenta_id=..., dueno_email=..., resumen=...)`, valida el contrato
   `aviso-ventas` y escribe el paso del estado de la corrida como `esperando_ventas` con su `aviso_id`.
2. `avisos.escribir_manifiesto_avisos([...])` deja `_avisos.json`.
3. La sesion envia cada aviso `automatico` y `pendiente` con el conector de Google Chat (o correo, segun `canal`; el correo declarado es el respaldo si Chat falla, campo `canal_respaldo`),
   guarda `referencia_mensaje` y `enviado_en`, y sube el aviso a `06-estado`. Los `con_aprobacion` se muestran a
   Cristian antes de enviar. Si el conector falla, `fallido`: se informa y no se reintenta en bucle.
4. La corrida sigue con lo demas y deja esa cuenta en espera. Esperar a ventas no bloquea el resto de la lista.

## Reanudar y leer la respuesta
Al empezar cualquier corrida, el orquestador revisa los avisos abiertos de `06-estado`. Lee las respuestas en el mismo
chat y las registra con `avisos.registrar_respuesta(aviso, decision, texto)`. Si la respuesta es ambigua, no se asume:
se le pregunta a Cristian. Con respuesta registrada, la cuenta continua desde su paso.

## Plazos y escalamiento
`avisos.estado_plazo(aviso)` devuelve la accion: esperar, recordar, escalar, pasar a observacion o informar a Cristian.
Plazo vencido: un recordatorio al mismo destinatario. Si sigue sin respuesta: se avisa a la persona de
`escalamiento` (puntos con `al_vencer: escalar`) o la cuenta pasa a observacion (puntos con `al_vencer: observacion`,
segun los criterios de salida de la metodologia). Los dias son habiles de lunes a viernes, sin festivos.

## Tarea programada
Una corrida programada si envia los avisos internos: es el unico mensaje que no espera a nadie. Todo lo demas
(aprobar objetos, politica de contacto) sigue esperando a una persona y queda en el paquete de pendientes.

## Puntos de intervencion
Ver `puntos-de-intervencion.json`. Cada punto tiene titulo completo, skill, rol destinatario, plazo y que pasa al vencer.


## Contenido del primer aviso (lista de la semana)
El aviso `lista-lunes` lleva, por cada cuenta, un resumen basico y no la investigacion completa: nombre y dominio, industria, tamano y pais si se conocen (de Buyer Intent o fuentes publicas), que miro y cuantas personas, ultima visita, puntaje con sus componentes y modo de contacto propuesto. Nunca nombres ni datos de personas. La ficha completa con contactos se hace solo para las cuentas que ventas apruebe en su respuesta.

El `lista-lunes` lleva ademas, por cuenta, un contacto sugerido (nombre, cargo, tipo y canales disponibles, con su fuente publica) o el motivo por el que no se localizo a nadie. Nunca lleva correo ni telefono: esos datos se entregan con la ficha, solo de las cuentas aprobadas. Si la cuenta queda sin persona o con un candidato sin canal directo (correo, telefono o perfil), se envia `contacto-pendiente` al dueño o al coordinador, que puede aportar a una persona o un canal, o dejar la cuenta en observacion.
Donde queda cada texto: el manifiesto local `_avisos.json` (no se sube a Drive) lleva el mensaje completo con el contacto sugerido, que es el que se envia por Chat. El aviso que se guarda en `06-estado` no lleva nombres de personas del prospecto (`avisos.aviso_para_subir`). Los datos de personas viven solo en `07-privado`.

## Registro de lo que ocurre en cada toque
Ventas registra lo ejecutado en HubSpot (llamada o nota en la empresa) o lo responde al aviso: fecha, resultado (sin respuesta, no contesto, conversacion, respuesta positiva, respuesta negativa, baja) y una nota corta. El plugin lo lee al empezar cada corrida y lo usa como contexto del siguiente toque. Una respuesta negativa o una baja detiene la secuencia de esa cuenta y activa el aviso correspondiente.
