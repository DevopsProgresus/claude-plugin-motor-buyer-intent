# motor-buyer-intent

Plugin de Claude para el proceso de acercamiento comercial a empresas con intencion de compra que HubSpot Buyer Intent detecta en un sitio web. Convierte la metodologia en insumos revisables: lista de la semana, fichas de cuenta, borradores de toques y plan de objetos de HubSpot.

Pensado para Progresus (progresus.co), pero no lleva ningun cliente adentro: cada unidad compartida de Drive declara el suyo en `destinos.json`.

## Instalacion
En Claude Code: `/plugin install motor-buyer-intent --marketplace DevopsProgresus/claude-plugin-motor-buyer-intent`
En la organizacion (claude.ai y Cowork): un Owner sincroniza el repositorio desde Organization settings > Plugins & skills > Add > Sync from GitHub.

## Principios
- **Todo el estado vive en una unidad compartida de Drive**, no en la conversacion. Si el chat se pierde, la siguiente corrida lee todo desde Drive.
- **Contratos JSON** con esquema y validador para cada pieza de trabajo.
- **El plugin no envia mensajes a la empresa prospecto.** Redacta, prepara y propone; aprueban y envian personas.
- **Avisos obligatorios a ventas.** En todo punto donde el area comercial interviene o verifica, el plugin envia un aviso directo a la persona responsable y la cuenta espera su respuesta.
- **HubSpot solo con documentacion oficial verificada** y con aprobacion antes de crear nada.
- **Sin ningun dato de personas fuera de la carpeta privada.** Los nombres viajan solo en el aviso de Chat a ventas y se depuran si la cuenta no se aprueba.
- **LinkedIn solo a mano.** El plugin no consulta ni automatiza LinkedIn; arma enlaces de busqueda que una persona abre.

## Skills (8)
| Skill | Para que |
|---|---|
| `nucleo-buyer-intent` | Biblioteca: protocolo de Drive, esquemas, validador, puntaje, metodologia |
| `entrada-semanal` | Lee señales, triaje, puntaje, modo de contacto, lista de la semana |
| `resolucion-de-contacto` | Localiza decisores o jefes de area de cada cuenta a trabajo (CRM, fuentes abiertas, LinkedIn manual) o declara por que no aparecio nadie |
| `ficha-de-cuenta` | Investiga la cuenta con fuente en cada dato y completa los contactos |
| `copy-de-toques` | Redacta secuencia multicanal o mensaje personal |
| `operacion-hubspot-bi` | Plan y creacion aprobada de objetos de HubSpot |
| `informe-de-ciclo` | Revision de viernes, cierre de semana 4, embudo y pendientes |
| `orquestador-buyer-intent` | Encadena todo con puertas de aprobacion y estado en Drive |

## Puesta en marcha en una unidad nueva
1. Conectar Google Drive y HubSpot en Claude.
2. Elegir la unidad compartida y crear las ocho carpetas de `skills/nucleo-buyer-intent/references/plantillas/destinos.plantilla.json`.
3. Completar `destinos.json` con los IDs reales y subirlo a `00-sistema`.
4. Pedirle a Claude "corre la entrada semanal": preguntara la unidad y confirmara antes de trabajar.

Detalle en `docs/guia-de-uso.md`.

## Pruebas
```
python skills/nucleo-buyer-intent/scripts/test_nucleo.py
```

## Estado
Version 0.2.0, fase 1: lectura y borradores. La creacion de objetos en HubSpot (fase 2) y de secuencias y flujos por API (fase 3) se habilitan despues de probarlas.
