---
name: entrada-semanal
description: "Corrida de entrada de Buyer Intent: lee las empresas nuevas, aplica exclusiones y triaje, calcula el puntaje, asigna modo de contacto y arma la lista de la semana con hasta 10 cuentas, mas las que tienen via rapida de 48 horas. Usala cada lunes, cuando entre una señal de puntaje alto, o cuando pidan la lista de la semana, el triaje o el puntaje de las empresas de Buyer Intent."
---

# Entrada semanal

**Proposito.** Convertir lo que HubSpot detecto en una lista corta, justificada y lista para que ventas la valide.

## Antes de empezar
Resuelve la unidad activa de Drive y baja `destinos.json` y el estado que necesites, siguiendo `nucleo-buyer-intent/references/protocolo-unidad-activa.md`. Sin unidad confirmada no se trabaja. Al terminar, valida cada contrato, arma `_publicar.json` y sube solo lo que declara.

## Entradas
- Empresas nuevas de Buyer Intent: ultimos 7 dias y la vista guardada de empresas totalmente nuevas con intencion de visita. Se leen por pantalla con el navegador de la app de escritorio (ver `nucleo-buyer-intent/references/metodologia.md`, seccion Lectura de Buyer Intent). Si el navegador no esta disponible, se detiene y lo declara como bloqueo.
- Empresas ya en el CRM: `search_intent_signals` y `search_crm_objects` de HubSpot para dueño, contactos, negocios y señales de 14 dias.
- Exclusiones vigentes y lista anterior, bajadas de Drive.

## Pasos
1. Aplicar Exclusiones. Una empresa excluida no se puntua.
2. Triaje de cada una: prospecto, cliente o usuario, lead atendido, competidor o dudoso. Los competidores nuevos se proponen para Exclusiones (el cambio lo hace una persona por pantalla).
3. Para cada prospecto: `python nucleo-buyer-intent/scripts/puntaje.py` con ajuste ICP, paginas, personas, dias desde la visita y señales de 14 dias. Contar las señales con `contar_senales` (modo personal con dos o mas) y anotar confianza de la señal.
4. Ordenar por puntaje, respetar el cupo de 10 y dejar el resto en cola, sin pasar de 30 dias desde la ultima visita.
5. Las de puntaje 5 o mas se marcan con via rapida de 48 horas y se avisa de inmediato, sin esperar al lunes.
6. Llenar `resumen_basico` de cada cuenta (industria, tamano, pais, que miro, por que ahora) solo con datos de la empresa y fuentes publicas. La lista queda en borrador, con el contacto de cada cuenta a trabajo `pendiente`, y no se valida ni se envia todavia.
7. Pasar las cuentas a trabajo por `resolucion-de-contacto`, que deja un contacto sugerido o el motivo de que no aparecio nadie. Con eso se valida y se escribe `lista-semana`. Registrar leidas, validas y a trabajo.
8. Generar el aviso `lista-lunes`: lleva el resumen de cada cuenta y su contacto sugerido (nombre, cargo y canales, nunca correo ni telefono) y pide aprobar, ajustar o pausar cuentas.

## Puntos de intervencion de ventas (aviso obligatorio)
Cada uno genera un aviso a ventas y deja la cuenta en espera hasta la respuesta:
- Lista de la semana lista, ya con el contacto de cada cuenta: aviso al coordinador de ventas (`lista-lunes`).
- Cuenta de puntaje 5 o mas: aviso al dueño o al coordinador dentro de 48 horas (`via-rapida-48h`).
- Cuenta con dueño en el CRM: aviso al dueño antes de contactarla (`cuenta-con-dueno`). Sin `aviso_id` en la lista, el validador no deja pasarla a trabajo.
- Lead ya atendido o enlace de descubrimiento abierto: aviso a quien envio el enlace (`lead-atendido`).
- Visitas al portal de soporte: aviso a Soporte (`cliente-usuario`).
Protocolo: `nucleo-buyer-intent/references/avisos-a-ventas.md`.

## Salida
`lista-semana-<fecha>.json` en `01-listas-semana`. En el chat: tabla corta con cuenta, tipo, puntaje, modo y destino.

## No hace
No busca personas (eso es `resolucion-de-contacto`), no investiga a fondo (eso es `ficha-de-cuenta`, solo para cuentas que ventas aprobo), no escribe mensajes y no modifica Exclusiones ni vistas de Buyer Intent.
