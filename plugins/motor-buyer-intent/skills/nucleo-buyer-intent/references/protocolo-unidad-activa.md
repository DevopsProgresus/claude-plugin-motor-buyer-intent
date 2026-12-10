# Protocolo de unidad activa

Define como una corrida sabe en que unidad compartida de Drive trabaja y como lee y escribe su estado sin
depender de ninguna conversacion de Claude. Lo siguen las siete skills antes de tocar cualquier archivo.

**Principio.** La entrada es la unidad compartida. El cliente es un dato derivado de `destinos.json`. No existe un
registro central de clientes. El mecanismo vive en `scripts/espacio.py`.

## Paso 0. Resolver la unidad
En este orden: variable de entorno `BI_UNIDAD`; `_unidad-activa.json` en la raiz del espacio de trabajo; si ninguna
existe, se pregunta a la persona. Preguntar es barato, escribir en la unidad equivocada no.
En tarea programada, la unidad debe llegar en `BI_UNIDAD` o en el prompt de la tarea.

## Paso 1. Bajar destinos.json
Con el conector de Google Drive, localiza `00-sistema/destinos.json` en la unidad y bajalo a la raiz del espacio de
trabajo (`espacio.base()`). Es el primer insumo de toda corrida. Si no existe, la corrida se detiene.
Para crear la estructura en una unidad nueva: partir de `plantillas/destinos.plantilla.json`, crear las ocho
carpetas con el conector (con aprobacion de Cristian), completar los IDs y subir el archivo a `00-sistema`.

## Paso 2. Fijar y confirmar
`espacio.fijar_unidad(nombre, id)` valida `destinos.json`, deriva el cliente y escribe `_unidad-activa.json`.
Se anuncia `espacio.texto_confirmacion()`. En corrida programada se registra la confirmacion automatica en el log.
Si la persona corrige la unidad, se reinicia desde el paso 0.

## Paso 3. Aislamiento
`espacio.base_cliente()` devuelve `<base>/<cliente>/`. Todo lo del cliente, incluidos sus contratos
(`espacio.ruta_contrato()`), vive ahi.

## Paso 4. Coherencia
Antes de leer o escribir un contrato, `valida_contrato.py ... --coherencia` comprueba que su `cliente` sea el activo.

## Leer el estado desde Drive
Al empezar, la skill baja lo que necesita: `06-estado/` (estado de la corrida anterior), `01-listas-semana/` (ultima
lista), `02-fichas/` (fichas de las cuentas que va a tocar). Busca por carpeta con el ID de `destinos.json`
(`search_files` con `parentId`), nunca por nombre suelto. Lee con `download_file_content` o `read_file_content`.

## Escribir el estado en Drive
1. Trabaja solo en `base_cliente()/trabajo/`.
2. Valida cada contrato con `valida_contrato.py`.
3. `espacio.escribir_manifiesto([...])` crea `_publicar.json`. Rechaza carpetas privadas.
4. Sube cada archivo del manifiesto con `create_file` (nuevo) o `update_file` (existente), con `parentId` de la
   carpeta resuelta. Marca cada archivo como subido.
5. Confirma leyendo de vuelta el archivo subido.
El conector solo puede modificar archivos que creo el mismo. Si falla un `update_file`, se sube una version nueva con
fecha en el nombre y se avisa. No se reintenta en bucle.
El conector puede pedir aprobacion humana por operacion. Si una corrida programada se bloquea ahi, queda registrada
en `estado-corrida` como bloqueo.
