# Metodologia (version 3, 2026-12-10)

Fuente: carpeta `01-metodologia` del proyecto Plan Buyer Intent Progresus. Si algo cambia alla, se actualiza aqui.

## Triaje (paso 0, antes de investigar)
Tipo de visitante: prospecto, cliente o usuario (portal de soporte con login o cliente en el CRM), lead ya atendido
(abrio el formulario o el enlace de reunion de descubrimiento, o tiene contacto, reunion o negocio), competidor
(agencia o partner de HubSpot, o en Exclusiones) o dudoso. Solo el prospecto sigue. Los demas se derivan o se excluyen.

## Puntaje de 0 a 7 (`scripts/puntaje.py`)
Ajuste ICP 0 o 1. Paginas: inicio o politica 0, blog 1, servicios o precios 2 (Visitor Intent suma 1). Personas: 1 es 0,
2 es 1, 3 o mas es 2. Recencia: mas de 30 dias 0, 15 a 30 dias 1, 14 dias o menos 2.
5 o mas: Trabajar. 3 y 4: segunda prioridad. 0 a 2: observacion. Tope de frescura: con mas de 30 dias sin visita no se
pasa de segunda prioridad. Confianza de la señal alta, media o baja; con baja no se avanza.

## Convenciones del puntaje
Cada punto responde a una pregunta. Ajuste (0 o 1): la empresa encaja con el ICP. Paginas (0 a 2): que tan cerca de una compra esta lo que miro, de inicio o politica (0) a blog (1) y servicios o precios (2); Visitor Intent suma 1 como minimo. Personas (0 a 2): cuantas personas distintas de la empresa visitaron, 1 es 0, 2 es 1, 3 o mas es 2. Recencia (0 a 2): hace cuanto fue la ultima visita, mas de 30 dias 0, 15 a 30 dias 1, 14 dias o menos 2. El total, de 0 a 7, ubica la cuenta: 5 o mas Trabajar (via rapida de 48 horas), 3 y 4 segunda prioridad (2 toques por correo), 0 a 2 observacion (no se contacta, se re-puntua cada mes). Con mas de 30 dias desde la ultima visita nunca pasa de segunda prioridad.

## Señales y modo personal
Una señal es un hecho distinto de interes de la misma empresa en los ultimos 14 dias: (1) vio servicios o precios, (2) Visitor Intent activo, (3) tres o mas personas distintas, (4) visitas en dos o mas dias distintos. `puntaje.py` las cuenta con `contar_senales`.
El modo depende del numero de señales y es independiente del puntaje: el puntaje dice cuanto priorizar, las señales dicen como acercarse. Todos los mensajes son personalizados; lo que cambia es la profundidad y quien los envia. Modo personal (dos o mas señales, equivale a ABM 1:1): investigacion y mensaje propios de esa empresa y persona, enviado por el vendedor desde su cuenta, con llamada como primer toque si hay persona conocida con telefono. Secuencia (una señal, equivale a 1:pocos): mensajes personalizados por tema, industria y necesidad, enviados desde HubSpot tras la aprobacion, con el correo primero. El modo es una recomendacion que ventas puede cambiar.

## Resolucion de contacto
Buyer Intent entrega empresas, no personas: HubSpot identifica la empresa por la direccion IP de quien navega. Por eso cada cuenta a trabajo pasa por `resolucion-de-contacto` antes de avisar a ventas (solo las hasta 10 de la semana, no las 79). Orden de fuentes: (1) CRM por dominio, (2) fuentes abiertas (sitio de la empresa, prensa), (3) agente de prospeccion de HubSpot si la cuenta lo tiene, y como ultimo recurso la busqueda manual del vendedor en LinkedIn con un enlace ya armado. Se buscan primero decisores (gerente general, dueño, directores) y luego jefes de area segun la necesidad (`scripts/contactos.py`).
Garantia: cada cuenta a trabajo llega a ventas con su estado de contacto dicho con claridad: `con_contacto` (persona con al menos un canal directo), `candidato_sin_canal` (nombre, cargo y fuente, sin correo, telefono ni perfil) o `sin_contacto_localizado` (con motivo). En los dos ultimos se pide ayuda con el aviso `contacto-pendiente`. No se garantiza correo ni telefono: LinkedIn y las fuentes abiertas dan nombre y cargo. Si solo hay LinkedIn, el primer toque es manual del vendedor; no se adivinan correos y los buzones genericos (clientes@, info@) no cuentan.
Sin dominio confirmado con Buyer Intent no se le asigna ninguna persona a una empresa.
Cobertura medida (piloto del 2026-12-10, 5 cuentas de segunda prioridad, solo con el nombre de la empresa y fuentes abiertas): 1 con candidato con nombre, cargo y fuente (sin canal directo), 4 sin candidato; 2 no se pudieron identificar solo por el nombre; 0 con correo o telefono de un decisor; las 2 con sitio propio publicaban solo correos y lineas de atencion generales. Es una muestra pequeña y sin el dominio que muestra Buyer Intent: sirve para no prometer mas de lo que se logra, no como cifra de cobertura.
Los datos de las cuentas que ventas no apruebe se depuran de `07-privado`.

## Modos de contacto
Personal: dos o mas señales de la misma empresa en 14 dias. Mensaje escrito a mano, con contexto de por que ahora.
Secuencia: una sola señal. Cuatro a cinco toques multicanal (correo, LinkedIn manual, llamada de ventas) con dos o
tres contactos de cargos distintos. Segunda prioridad: 2 toques por correo. El mensaje habla del tema de interes,
nunca de la visita.

## Tiempos
Corrida base los lunes. Via rapida de 48 horas para puntaje 5 o mas. El resto, dentro de 5 dias habiles y nunca con
mas de 30 dias desde la ultima visita. Cupo de 10 cuentas por semana.

## Ciclo
Lunes: entrada. Viernes: revision con ventas. Mensual: re-puntuar observacion, revisar Exclusiones y creditos.
Cada 60 dias por cuenta cerrada. Trimestral: recalibrar umbrales, ICP y meta. Reingreso solo con visita nueva y mayor
puntaje, y 60 dias entre toques a la misma cuenta salvo visita a servicios. Quien pidio baja no vuelve a entrar.

## Entrega a ventas
Dueño en ventas, 2 dias habiles para tomar la conversacion, con el contexto de por que ahora. Se mide respuestas
positivas y reuniones. Meta propuesta de 10 a 15 oportunidades por mes, a recalibrar con datos propios tras las
primeras 10 cuentas (la referencia de 3,4 % de respuesta a correo frio viene de blogs de proveedores).

## Lectura de Buyer Intent
No hay herramienta de HubSpot que lea la lista de Buyer Intent. Se lee por pantalla, con el navegador de la app de
escritorio abierto: pestaña Top page views con periodo Last 90 days (por defecto muestra 7), pestaña About para la
descripcion. La tabla carga unas 11 filas a la vez y no tiene exportacion a CSV. `search_intent_signals` solo ve
empresas que ya estan en el CRM, lo que cubre el auto-add de las 8 vistas guardadas.

## Pendientes sin verificar en documentacion oficial
Como se registra una lista de no contactar y que evento dispara el flujo de entrega a ventas. No se asumen: se
verifican antes de crearlos.
