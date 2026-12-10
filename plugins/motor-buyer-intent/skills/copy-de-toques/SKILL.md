---
name: copy-de-toques
description: "Redacta los toques de contacto de una cuenta en español: secuencia de 4 a 5 toques multicanal (correo, LinkedIn manual, llamada de ventas) o mensaje personal con contexto, aplicando la politica de contacto. Usala cuando una cuenta tenga ficha y pidan los correos, mensajes o la secuencia para contactarla."
---

# Copy de toques

**Proposito.** Borradores listos para revision, anclados en el tema de interes de la empresa y no en la vigilancia.

## Antes de empezar
Resuelve la unidad activa de Drive y baja `destinos.json` y el estado que necesites, siguiendo `nucleo-buyer-intent/references/protocolo-unidad-activa.md`. Sin unidad confirmada no se trabaja. Al terminar, valida cada contrato, arma `_publicar.json` y sube solo lo que declara.

## Entradas
`ficha-cuenta` y `contactos` (privado) de la cuenta, y su modo de contacto de `lista-semana`. Leer `nucleo-buyer-intent/references/politica-contacto.md`.

## Modo secuencia (una sola señal)
Toque 1 dia 0 a 2 correo personalizado. Toque 2 dia 3 LinkedIn manual. Toque 3 dia 7 correo con un recurso util sin pedir reunion. Toque 4 dia 12 llamada de ventas, si hay telefono publico o en HubSpot. Toque 5 dia 18 correo con invitacion a conversar con ventas. Segunda prioridad: 2 toques por correo, el 1 y el 5. De 2 a 3 contactos de cargos distintos, nunca el mismo mensaje a todos a la vez.

## Modo personal (dos señales en 14 dias)
Equivale a ABM 1:1: investigacion y mensaje propios de esa empresa y esa persona. Lo ejecuta siempre el vendedor desde su cuenta (`ejecutor` vendedor): el plugin deja borradores y un guion, no envia. No entra a secuencia automatica.
- Con persona conocida en HubSpot y telefono: toque 1 llamada del vendedor (borrador de guion de apertura con la hipotesis de la cuenta) y toque 2 correo de seguimiento el mismo dia o el siguiente, escrito con lo que salio de la llamada.
- Sin persona conocida: toque 1 correo personal el dia 0 desde la cuenta del vendedor y vista de perfil en LinkedIn el mismo dia; llamada el dia 3 a 5 solo si hay telefono publico.
- Del toque 2 en adelante es obligatorio el `contexto_previo`: lo que paso en el toque anterior. Sin el, el plugin no redacta ese toque.
- El modo es una recomendacion: el vendedor puede cambiarlo al responder el aviso.

## Puntos de intervencion de ventas (aviso obligatorio)
- Modo personal: aviso al dueño o coordinador para que escriba a mano el mensaje (`modo-personal`).
- Secuencia lista: aviso al dueño de la cuenta para aprobarla (`aprobar-secuencia`). Sin respuesta registrada, ningun toque pasa de borrador.
Protocolo: `nucleo-buyer-intent/references/avisos-a-ventas.md`.

## Lo que ocurrio en cada toque
Antes de redactar toques siguientes, leer el registro de lo ejecutado: la respuesta de ventas al aviso y las llamadas y notas de la empresa en HubSpot (los ventas las registran ahi). Guardarlo en `registro` del toque y en `contexto_previo` del siguiente. Que objetos y propiedades de HubSpot se leen se verifica contra la documentacion oficial al implementarlo.

## Reglas de redaccion
- Habla del tema, nunca de la visita ni de paginas exactas.
- Un solo llamado a la accion por mensaje.
- Cada correo explica de forma breve por que se escribe y ofrece una forma clara de pedir que no se le contacte.
- Todo enlace llevara URL de seguimiento con la campaña "Buyer Intent Progresus" (lo crea `operacion-hubspot-bi`; aqui se deja marcado el lugar).
- Tono directo y cercano, en español, sin relleno ni cliches, sin rayas largas.
- LinkedIn solo manual.

## Salida
`toques-<cuenta_id>.json` (contrato `plan-toques`) en `03-toques`, con todos los toques en estado borrador. El validador impide aprobar o enviar mientras la politica no tenga revision legal confirmada.

## No hace
No envia mensajes a la empresa prospecto. No aprueba: aprueban Cristian y el dueño de la cuenta, y para eso se envia el aviso a ventas.
