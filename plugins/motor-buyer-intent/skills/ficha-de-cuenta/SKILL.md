---
name: ficha-de-cuenta
description: "Investiga una cuenta de la lista de la semana y deja su ficha con fuente en cada dato: identidad, señal, cruce con el portafolio de Progresus, por que ahora y de 2 a 3 contactos con cargo y fuente. Usala cuando una cuenta pase a trabajo o pidan la ficha, la investigacion o los contactos de una empresa de Buyer Intent."
---

# Ficha de cuenta

**Proposito.** Que ventas y Marketing sepan quien es la empresa, que miro en progresus.co y que se le puede ofrecer, con evidencia.

## Antes de empezar
Resuelve la unidad activa de Drive y baja `destinos.json` y el estado que necesites, siguiendo `nucleo-buyer-intent/references/protocolo-unidad-activa.md`. Sin unidad confirmada no se trabaja. Al terminar, valida cada contrato, arma `_publicar.json` y sube solo lo que declara.

## Entradas
Solo cuentas que ventas aprobo en la respuesta al aviso de la lista de la semana. La cuenta en `lista-semana` (destino trabajar o cola), su señal y la ficha anterior si existe en `02-fichas`.

## Pasos
1. Identidad: dominio, pais, tamano, sector, con el sitio y LinkedIn. Si el nombre se confunde con otra empresa, queda como hipotesis hasta confirmar el dominio. Con confianza baja no se avanza.
2. Señal: paginas vistas, visitantes, fechas. Todo lo que sigue se acota a lo que la empresa miro.
3. Investigacion: que vende y a quien, presencia digital, noticias que expliquen por que ahora. Cada dato en `hechos` con su URL. Sin fuente no entra.
4. Cruce con el portafolio (sitio en HubSpot CMS, WordPress, Shopify o WooCommerce, SEO y growth, Progresus Apps): de 1 a 3 necesidades. Sin pagina visitada que la respalde, la necesidad es `hipotesis_debil`.
5. Contactos: parte del `contactos-<cuenta_id>.json` que dejo `resolucion-de-contacto` y lo completa hasta 2 o 3 cargos distintos, de HubSpot o de fuentes publicas, con su `tipo` (decisor o influenciador) y su fuente. Va a `07-privado`, con `no_contactar` falso o verdadero. Si la cuenta no tiene ese archivo, se corre antes `resolucion-de-contacto`.
6. `por_que_ahora`: una frase para ventas, sin datos sensibles.
7. Validar `ficha-cuenta` y `contactos`.

## Puntos de intervencion de ventas (aviso obligatorio)
Si al investigar aparece un dueño en el CRM, un contacto o negocio previo, o un caso de cliente o usuario que antes no se vio, se genera el aviso que corresponda (`cuenta-con-dueno`, `lead-atendido` o `cliente-usuario`) y la ficha queda en espera, sin pasar a toques. Protocolo: `nucleo-buyer-intent/references/avisos-a-ventas.md`.

## Salida
`ficha-<cuenta_id>.json` en `02-fichas` y `contactos-<cuenta_id>.json` en `07-privado`.

## No hace
No escribe mensajes, no contacta a nadie y no usa informacion que no tenga fuente. Si la cuenta tiene dueño en el CRM, lo registra: el dueño aprueba antes de cualquier contacto.
