---
name: nucleo-buyer-intent
description: "Biblioteca unica del plugin motor-buyer-intent. Contiene el protocolo de unidad activa en Drive, los nueve esquemas JSON (destinos, lista-semana, ficha-cuenta, contactos, plan-toques, plan-hubspot, estado-corrida, informe-ciclo, aviso-ventas), el validador, el calculo de puntaje y la metodologia. No genera entregables. Usala antes que cualquier otra skill del plugin, para resolver la unidad compartida de Drive y validar contratos."
---

# Nucleo Buyer Intent

Fuente unica de verdad del plugin. No produce entregables: entrega reglas, contratos, validadores y el protocolo
de almacenamiento a las otras siete skills.

**Regla maestra.** Ninguna skill define su propia regla de puntaje, su propio esquema ni su propia ruta de Drive.
Si hace falta una regla nueva, se agrega aqui.

## Paso cero obligatorio: unidad activa en Drive

Todo el estado vive en una unidad compartida de Drive, nunca en la conversacion. Antes de cualquier otra cosa,
sigue `references/protocolo-unidad-activa.md`:

1. `python scripts/espacio.py estado` resuelve la unidad (variable `BI_UNIDAD` o `_unidad-activa.json`). Si no hay
   ninguna, pregunta en que unidad compartida se trabaja. No la infieras.
2. Baja `00-sistema/destinos.json` de esa unidad con el conector de Google Drive a la raiz del espacio de trabajo.
3. `python scripts/espacio.py validar-destinos`, y despues fija la unidad y anuncia la confirmacion de una linea.
4. Baja del Drive el estado que la corrida necesite (ultima lista, fichas, estado de corrida).

Sin `destinos.json` valido la corrida se detiene y lo dice. No se crea ni se asume.

## Regla de avisos al area comercial

En todo punto donde ventas interviene o verifica, la skill genera un aviso directo y la corrida espera la respuesta
para continuar. Por defecto el aviso se envia: no es opcional ni depende de que alguien lo recuerde.
El catalogo de puntos esta en `references/puntos-de-intervencion.json` (`python scripts/avisos.py puntos`).
Detalle del envio, la espera y el plazo en `references/avisos-a-ventas.md`.

## Que contiene

| Necesitas | Lee |
|---|---|
| Resolver la unidad, bajar y subir por Drive | `references/protocolo-unidad-activa.md` |
| Forma de cada contrato y reglas de negocio | `references/contratos.md` y `references/esquemas/` |
| Triaje, puntaje, modos de contacto, ciclo | `references/metodologia.md` |
| Cuidados de datos, origen de los contactos y politica de contacto | `references/politica-contacto.md` |
| Avisos a ventas, plazos y escalamiento | `references/avisos-a-ventas.md` y `references/puntos-de-intervencion.json` |
| Completar `destinos.json` en una unidad nueva | `references/plantillas/destinos.plantilla.json` |

## Scripts

- `scripts/espacio.py`: unidad activa, destinos, aislamiento por cliente, manifiesto de publicacion.
- `scripts/valida_contrato.py <tipo> <archivo> [--coherencia]`: valida un contrato y sus reglas de negocio.
- `scripts/avisos.py`: catalogo de puntos de intervencion, aviso a ventas, destinatario, plazos, escalamiento y manifiesto `_avisos.json`.
- `scripts/contactos.py roles '<tamano>' <necesidad>...`: cargos a buscar en una cuenta, enlace manual de busqueda en LinkedIn, texto del contacto sugerido para el aviso y depuracion de datos de personas.
- `scripts/puntaje.py '<json>'`: puntaje, clasificacion, modo de contacto y via rapida de 48 horas.
- `scripts/test_nucleo.py`: pruebas. Correrlas antes de publicar una version.

## Reglas que no se rompen

1. El estado vive en Drive. La sesion solo tiene una copia de trabajo que se baja al empezar y se sube al terminar.
2. Nada se sube durante el trabajo. Solo se sube lo que declara `_publicar.json`, despues de validar cada contrato.
3. Las carpetas se resuelven siempre por clave logica contra `destinos.json`. Ningun ID de Drive en el codigo.
4. Los datos de personas viven solo en `07-privado`. No se publican en otra carpeta ni van a la bitacora.
5. Un contrato de otro cliente nunca se mezcla: `valida_contrato.py --coherencia` lo detiene.
6. El plugin no envia mensajes. Redactar no es enviar.
7. Los pendientes que se le piden a Cristian llevan el titulo completo de lo que se aprueba, nunca un codigo.
8. Sin rayas largas en ningun entregable: comas, puntos o dos puntos.
