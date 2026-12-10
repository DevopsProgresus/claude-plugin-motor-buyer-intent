---
name: orquestador-buyer-intent
description: "Orquestador del plugin motor-buyer-intent. Es la unica skill que invoca a las demas: encadena entrada-semanal, ficha-de-cuenta, copy-de-toques, operacion-hubspot-bi e informe-de-ciclo con puertas de aprobacion, y guarda el estado de la corrida en Drive para poder reanudarla. Usala para correr el ciclo completo, la corrida del lunes, una tarea programada o para retomar una corrida interrumpida."
---

# Orquestador Buyer Intent

**Proposito.** Correr el ciclo de principio a fin, parar donde hay que decidir y poder retomar desde Drive aunque la conversacion se haya perdido.

## Antes de empezar
Resuelve la unidad activa de Drive y baja `destinos.json` y el estado que necesites, siguiendo `nucleo-buyer-intent/references/protocolo-unidad-activa.md`. Sin unidad confirmada no se trabaja. Al terminar, valida cada contrato, arma `_publicar.json` y sube solo lo que declara.

## Tipos de corrida
- `semanal` (lunes): entrada-semanal, luego ficha-de-cuenta y copy-de-toques por cada cuenta a trabajo.
- `viernes`: informe-de-ciclo (revision con ventas).
- `mensual`: re-puntuar observacion con ventana de 30 dias, revisar Exclusiones y creditos, informe-de-ciclo.
- `trimestral`: recalibrar umbrales, ICP y meta.
- `cierre_cuenta`: cierre de semana 4 de una cuenta.
- via rapida de 48 horas: una sola cuenta de puntaje 5 o mas, dentro de 48 horas.

## Estado y reanudacion
Al empezar, busca en `06-estado` una corrida abierta del mismo tipo y pregunta si se retoma. Escribe `estado-corrida` despues de cada paso y lo sube a Drive. Un paso bloqueado queda con titulo completo y decision pedida.

## Puertas (la corrida se detiene y espera a una persona)
1. Validacion de la politica de contacto por Cristian, con revision legal. Mientras no exista, ningun toque pasa de borrador.
2. Aprobacion de cada secuencia por Cristian y por el dueño de la cuenta en ventas.
3. Aprobacion de cualquier objeto nuevo en HubSpot.
4. Confirmacion de ventas para entregar una cuenta.
En tarea programada no hay quien apruebe: la corrida prepara todo, deja las puertas abiertas y las lista en el paquete de pendientes.

## Reglas
- Es la unica skill que invoca a otras. Las demas no se llaman entre si.
- Ninguna corrida envia mensajes, modifica Exclusiones ni crea tareas programadas por su cuenta.
- Una tarea programada solo se crea cuando Cristian da el horario y la tarea. Para leer Buyer Intent necesita el navegador de la app de escritorio abierto.
- Si algo bloquea, se informa en el chat y en el paquete de pendientes.

## Salida
`corrida-<fecha>-<tipo>.json` (contrato `estado-corrida`) en `06-estado`, y un resumen corto: que se hizo, que espera decision.
