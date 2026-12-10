# Guia de uso

## Corridas tipicas
| Pides | Corre |
|---|---|
| "Corre la entrada semanal" | orquestador, tipo semanal |
| "Prepara el informe del viernes" | informe-de-ciclo |
| "Hay una cuenta con puntaje alto, atiendela ya" | orquestador, via rapida de 48 horas |
| "Haz la ficha de <empresa>" | ficha-de-cuenta |
| "Escribe los toques de <empresa>" | copy-de-toques |
| "Prepara lo que hay que crear en HubSpot" | operacion-hubspot-bi |
| "Retoma la corrida de ayer" | orquestador, lee 06-estado |

## Siempre al empezar
Claude resuelve la unidad de Drive, baja `destinos.json`, valida y te pide confirmar la unidad. Si no hay ninguna pista, pregunta.

## Carpetas de la unidad
`00-sistema` (destinos.json), `01-listas-semana`, `02-fichas`, `03-toques`, `04-plan-hubspot`, `05-informes`, `06-estado` y `07-privado` (contactos de personas, nunca se publican en otra carpeta).

## Que nunca hace
Enviar mensajes, modificar Exclusiones de Buyer Intent, crear tareas programadas por su cuenta o aprobar por ti. Las puertas son: politica de contacto validada con revision legal, aprobacion de cada secuencia, aprobacion de cada objeto de HubSpot y confirmacion de ventas.

## Tareas programadas
Solo se crean cuando das el horario y la tarea. Una corrida programada prepara todo, deja las puertas abiertas y las lista en el paquete de pendientes. Para leer Buyer Intent necesita el navegador de la app de escritorio abierto.

## Limites conocidos
- Buyer Intent se lee por pantalla: no hay herramienta de HubSpot para su lista, y la tabla no se exporta a CSV.
- `search_intent_signals` solo ve empresas que ya estan en el CRM.
- El conector de Drive solo modifica archivos que creo el mismo.
- Sin verificar en documentacion oficial: como se registra una lista de no contactar y que evento dispara el flujo de entrega a ventas.
