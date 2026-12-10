---
name: operacion-hubspot-bi
description: "Prepara y, solo con aprobacion, crea en HubSpot los objetos del proceso Buyer Intent: campaña, correos de marketing en borrador, plantillas de correo de ventas, secuencias, flujo de entrega a ventas y URL de seguimiento. Verifica cada paso contra la documentacion oficial. Usala cuando haya que crear, asociar o registrar elementos de HubSpot para este proceso."
---

# Operacion HubSpot para Buyer Intent

**Proposito.** Pasar de los borradores a los objetos de HubSpot sin inventar pasos y dejando constancia de todo.

## Antes de empezar
Resuelve la unidad activa de Drive y baja `destinos.json` y el estado que necesites, siguiendo `nucleo-buyer-intent/references/protocolo-unidad-activa.md`. Sin unidad confirmada no se trabaja. Al terminar, valida cada contrato, arma `_publicar.json` y sube solo lo que declara.

## Regla maestra
Ninguna instruccion de HubSpot sale de memoria. Cada paso se verifica contra knowledge.hubspot.com o developers.hubspot.com antes de proponerlo, y la URL consultada queda en `fuente_doc_url`. Si un paso no se puede verificar, se declara en `no_verificado` y no se asume. Se prefieren integraciones nativas y procesos simples. En el flujo de entrega a ventas no se incluyen verificaciones de propiedades. Las guias de configuracion se dan pantalla por pantalla.

## Que se puede hacer y por donde
- Campaña y objetos asociados: herramientas de HubSpot de campañas, con aprobacion previa y tabla de cambios propuestos.
- Correos de marketing: solo borrador, con confirmacion explicita antes de crear o editar.
- Registros del CRM: lectura y, con aprobacion, creacion o actualizacion.
- Secuencias y flujos: la documentacion de desarrolladores tiene API (Sequences y Workflows v4), pero no hay herramienta conectada. Se prueba primero con una secuencia de prueba y se registra `via: api` solo si funciona. Si no, `via: pantalla` con la guia paso a paso para una persona.
- Exclusiones, vistas de Buyer Intent y resumen por correo: solo por pantalla, por una persona.

## Pasos
1. Leer `lista-semana`, `toques-*` y el plan anterior.
2. Armar `plan-hubspot`: campaña, plantillas de correo de ventas, secuencias, URL de seguimiento con la campaña, enlace de reuniones asociado, flujo de entrega a ventas, negocio asociado al contacto que respondio.
3. Presentar la tabla de cambios y esperar aprobacion de Cristian.
4. Crear solo lo aprobado, uno a uno, y registrar `id_hubspot`, `aprobado_por` y `fuente_doc_url`.
5. Validar `plan-hubspot`.

## Puntos de intervencion de ventas
Cuando un objeto de HubSpot depende de ventas (por ejemplo el flujo de entrega o la plantilla de correo de ventas), el plan lo marca y el orquestador genera el aviso. La aprobacion de crear el objeto sigue siendo de Cristian.

## Salida
`plan-hubspot-<fecha>.json` en `04-plan-hubspot`.

## No hace
No envia mensajes, no inscribe contactos en secuencias sin aprobacion de la cuenta, no toca la lista de Exclusiones y no crea nada sin aprobacion registrada.
