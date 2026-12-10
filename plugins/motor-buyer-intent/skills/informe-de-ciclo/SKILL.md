---
name: informe-de-ciclo
description: "Arma la revision de los viernes con ventas, el cierre de la semana 4 por cuenta, el embudo mensual contra la meta y el paquete unico de pendientes y bloqueos para que Cristian los resuelva en una sola sesion. Usala cada viernes, cada mes o cuando pidan el informe, el estado o los pendientes del proceso Buyer Intent."
---

# Informe de ciclo

**Proposito.** Medir lo que importa y reunir en un solo lugar todo lo que espera una decision.

## Antes de empezar
Resuelve la unidad activa de Drive y baja `destinos.json` y el estado que necesites, siguiendo `nucleo-buyer-intent/references/protocolo-unidad-activa.md`. Sin unidad confirmada no se trabaja. Al terminar, valida cada contrato, arma `_publicar.json` y sube solo lo que declara.

## Entradas
Listas, fichas, planes de toques y de HubSpot de la unidad; respuestas y reuniones leidas de HubSpot (contactos, reuniones, negocios asociados a la campaña "Buyer Intent Progresus"); el informe anterior.

## Indicadores
Cuentas validas, errores de triaje (debe ser cero), dias al primer toque, respuestas positivas, reuniones, oportunidades, bajas y quejas. El indicador principal son las respuestas positivas y las reuniones, no las aperturas. La meta de 10 a 15 oportunidades por mes se compara con la cifra real y se recalibra tras las primeras 10 cuentas.

## Pasos
1. Calcular indicadores del periodo con datos de HubSpot. Lo que no se pueda medir se declara, no se estima.
2. Revision del viernes: respuestas, reuniones, cuentas que subieron de puntaje, pendientes de Carolina, Soporte y Angie.
3. Cierre de semana 4: por cuenta, seguir o pausar, a decision de ventas. Cuentas sin respuesta pasan a observacion con revision a 60 dias.
4. Paquete de pendientes: una lista unica con titulo completo de lo que se aprueba o ajusta y la decision pedida. Nunca codigos.
5. Validar `informe-ciclo`.

## Puntos de intervencion de ventas (aviso obligatorio)
- Revision de los viernes: aviso al coordinador con el resumen del periodo (`revision-viernes`).
- Cierre de semana 4 de cada cuenta: aviso al dueño para decidir seguir o pausar (`cierre-semana-4`). Sin respuesta, se recuerda y la cuenta pasa a observacion segun los criterios de salida.
Protocolo: `nucleo-buyer-intent/references/avisos-a-ventas.md`.

## Salida
`informe-<tipo>-<fecha>.json` en `05-informes` y un resumen corto en el chat con el paquete de pendientes.

## No hace
No cambia el estado de las cuentas por su cuenta: propone y ventas decide.
