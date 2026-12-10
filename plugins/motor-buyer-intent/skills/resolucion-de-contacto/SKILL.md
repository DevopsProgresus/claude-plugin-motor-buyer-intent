---
name: resolucion-de-contacto
description: "Localiza a quien escribirle en cada cuenta de Buyer Intent, que llega como empresa y sin persona: busca decisores (gerentes, directivos, dueños) o jefes de area en el CRM por dominio y en fuentes abiertas, deja el contacto sugerido con cargo, canales disponibles y fuente, y si no aparece nadie lo declara con el motivo. Usala en cada corrida semanal antes de avisar a ventas, o cuando pidan encontrar el contacto, el decisor o la persona de una empresa detectada."
---

# Resolucion de contacto

**Proposito.** Que ventas reciba cada cuenta con una persona concreta para empezar los toques, o con el motivo claro de por que no se encontro a nadie. Buyer Intent identifica empresas por su direccion IP, no personas: este paso cierra ese hueco.

## Antes de empezar
Resuelve la unidad activa de Drive y baja `destinos.json` y el estado que necesites, siguiendo `nucleo-buyer-intent/references/protocolo-unidad-activa.md`. Sin unidad confirmada no se trabaja. Al terminar, valida cada contrato, arma `_publicar.json` y sube solo lo que declara. Los contactos solo van a `07-privado`.

## Entradas
- Las cuentas con destino `trabajar` del borrador de `lista-semana` (hasta 10, mas las de via rapida de 48 horas). No se busca a nadie en las cuentas de cola ni de observacion.
- De cada cuenta: dominio, tamaño, industria, la URL de la pagina de la empresa en LinkedIn que muestra Buyer Intent y, si ya hay ficha, las necesidades detectadas.

## Pasos
0. **Confirmar la empresa.** Se busca a una persona solo si el dominio de la empresa esta confirmado con Buyer Intent. Con solo el nombre, empresas como "Fulcrum" o "Income Digital" se confunden con decenas de otras y se le atribuiria una persona a la empresa equivocada. Sin dominio confirmado la cuenta sale como `sin_contacto_localizado` con el motivo "empresa sin identificar".
1. **Roles objetivo.** `python nucleo-buyer-intent/scripts/contactos.py roles '<tamaño>' <necesidad> ...`. Da primero quienes deciden segun el tamaño (en una empresa pequeña, gerencia general o dueño; en una grande, direccion de marketing, tecnologia o comercial) y luego jefes de area segun la necesidad. Se busca un decisor y, si se puede, un influenciador.
2. **CRM por dominio (gratis, siempre primero).** `search_crm_objects` sobre contactos con correo de ese dominio, tengan o no la empresa asociada. Es solo lectura: no se asocia ni se crea nada. Quien tenga `no_contactar` o una baja se registra y no cuenta. Si el contacto o la empresa tiene dueño, se avisa con `cuenta-con-dueno`.
3. **Fuentes abiertas.** Busqueda web y lectura del sitio de la empresa (nosotros, equipo, contacto), prensa y directorios publicos. Se toma solo nombre y cargo publicados, con su URL. Los correos genericos (clientes@, info@, hola@, ventas@) y las lineas de servicio al cliente no cuentan: son buzones de la empresa, no de quien decide, y el validador los rechaza. Un correo o telefono entra solo si la propia empresa lo publica en su sitio (`publico_en_sitio`). Nunca se adivina un correo por patron, porque los rebotes dañan la reputacion del dominio de envio. No se toman datos personales ajenos a la funcion profesional.
4. **Agente de prospeccion de HubSpot (solo si la cuenta lo tiene).** Antes de usarlo, confirma en la documentacion oficial que esta disponible y cuanto cuesta en creditos. Propone hasta tres contactos por empresa y depende de proveedores externos conectados. Crear o activar un play es crear un objeto en HubSpot: pasa por la puerta de aprobacion y no lo hace esta skill por su cuenta.
5. **LinkedIn, solo manual.** El plugin no consulta LinkedIn de forma automatica ni abre perfiles: las condiciones de LinkedIn vetan los bots y el riesgo recae sobre la cuenta de quien lo use. Solo lee la URL de la empresa que muestra Buyer Intent y arma, con `enlace_busqueda_personas`, un enlace de busqueda del cargo dentro de esa pagina para que una persona lo abra. Es una ayuda: si el formato cambia, se busca a mano.
6. **Seleccion.** De 1 a 3 contactos, cada uno con `tipo` (decisor o influenciador), `fuente` y `fuente_url` o perfil, y los canales realmente disponibles: `correo` si hay correo verificable, `llamada` si hay telefono, `linkedin_manual` si hay perfil. Se prefiere un decisor y un influenciador de areas distintas.
7. **Guardar.** `contactos-<cuenta_id>.json` en `07-privado`, con `resolucion`: estado, dominio confirmado, fuentes consultadas, roles buscados y el enlace de busqueda. Tres estados: `con_contacto` (una persona con al menos un canal directo), `candidato_sin_canal` (persona con nombre, cargo y fuente publica pero sin correo, telefono ni perfil verificables, por ejemplo el rector de una institucion) y `sin_contacto_localizado` (nadie, con el motivo y al menos dos fuentes consultadas). Validar con `valida_contrato.py contactos`.
8. **Lista y aviso.** Completar `contacto` de la cuenta en `lista-semana` con `estado_para_lista` (sin nombres) y redactar la frase del aviso con `texto_aviso`: nombre, cargo, tipo, canales y fuente publica, nunca correo ni telefono. Si el estado no es `con_contacto`, generar el aviso `contacto-pendiente`, poner su `aviso_id` en la cuenta y dejarla en espera.
9. **Depurar.** Cuando ventas responde el aviso de la lista, mover a la papelera de Drive los contactos de las cuentas que no aprobo (`archivos_a_depurar`). Se conserva solo lo necesario para trabajar las aprobadas y la marca `no_contactar` de quien pidio no ser contactado.

## Que se garantiza y que no
Se garantiza que cada cuenta a trabajo llegue a ventas con su estado dicho con claridad: una persona con canal, un candidato sin canal o el motivo por el que no se encontro a nadie, y el validador lo exige. No se garantiza una persona con canal directo: LinkedIn y las fuentes abiertas dan nombre y cargo, rara vez correo o telefono. En el piloto de 5 cuentas (ver `metodologia.md`) ninguna llego con un correo directo de un decisor. Si solo hay LinkedIn, el primer toque lo hace el vendedor ahi; si hay telefono publico de la empresa, la llamada va a la central.

## Puntos de intervencion de ventas (aviso obligatorio)
- Sin contacto con canal directo (candidato sin canal o nadie localizado): aviso al dueño de la cuenta o al coordinador, que puede aportar a una persona o un canal, o dejar la cuenta en observacion (`contacto-pendiente`).
- Contacto o empresa con dueño en el CRM: `cuenta-con-dueno`.
Protocolo: `nucleo-buyer-intent/references/avisos-a-ventas.md`.

## Salida
`contactos-<cuenta_id>.json` en `07-privado` y la parte `contacto` de cada cuenta en `lista-semana`.

## No hace
No envia mensajes, no crea ni asocia contactos en HubSpot, no adivina correos, no automatiza LinkedIn, no compra ni descarga bases de datos externas y no busca personas en cuentas que no estan a trabajo.
