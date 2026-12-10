#!/usr/bin/env python3
"""Espacio de trabajo y unidad activa de motor-buyer-intent.

La entrada es la unidad compartida de Drive. El cliente es un dato derivado de
destinos.json. Este modulo no habla con Drive: baja y sube archivos la sesion de
Claude con el conector de Google Drive, y este modulo solo decide rutas, valida
y deja constancia.
"""
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone

CARPETAS_OBLIGATORIAS = [
    "00-sistema", "01-listas-semana", "02-fichas", "03-toques",
    "04-plan-hubspot", "05-informes", "06-estado", "07-privado",
]
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")


class UnidadNoResuelta(Exception):
    pass


class DestinosInvalidos(Exception):
    pass


class IncoherenciaDeUnidad(Exception):
    pass


def base():
    """Raiz fija del espacio de trabajo local de la sesion."""
    return os.environ.get("BI_ESPACIO") or os.path.join(tempfile.gettempdir(), "motor-buyer-intent")


def _ruta_unidad_activa():
    return os.path.join(base(), "_unidad-activa.json")


def unidad_activa():
    """Resuelve la unidad: variable BI_UNIDAD, o _unidad-activa.json de la corrida."""
    nombre = os.environ.get("BI_UNIDAD")
    if nombre:
        return {"nombre_unidad": nombre, "id_unidad": os.environ.get("BI_UNIDAD_ID"), "origen": "entorno"}
    ruta = _ruta_unidad_activa()
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            d = json.load(f)
        d["origen"] = "archivo"
        return d
    raise UnidadNoResuelta(
        "No hay unidad activa: ni BI_UNIDAD ni _unidad-activa.json. Pregunta a la persona en que "
        "unidad compartida de Drive trabaja. No la infieras de la conversacion ni de la ultima usada."
    )


def _cargar_destinos():
    ruta = os.path.join(base(), "destinos.json")
    if not os.path.exists(ruta):
        raise DestinosInvalidos(
            "Falta destinos.json en la raiz del espacio de trabajo. Bajalo de 00-sistema/destinos.json "
            "de la unidad activa. Si la unidad no lo tiene, detente y dilo: no se crea ni se asume."
        )
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def validar_destinos(d):
    for campo in ("cliente", "unidad", "carpetas", "privadas"):
        if campo not in d:
            raise DestinosInvalidos(f"destinos.json: falta '{campo}'")
    if not SLUG.match(str(d["cliente"])):
        raise DestinosInvalidos("destinos.json: 'cliente' debe ser un slug en minusculas, por ejemplo 'progresus'")
    faltan = [c for c in CARPETAS_OBLIGATORIAS if c not in d["carpetas"]]
    if faltan:
        raise DestinosInvalidos(f"destinos.json: faltan carpetas {faltan}")
    for clave, c in d["carpetas"].items():
        if not isinstance(c, dict) or not c.get("id"):
            raise DestinosInvalidos(f"destinos.json: la carpeta '{clave}' no tiene id")
        if str(c["id"]).upper().startswith("COMPLETAR"):
            raise DestinosInvalidos(f"destinos.json: la carpeta '{clave}' sigue sin completar")
    v = d.get("ventas")
    if v is not None:
        if not v.get("dominio_interno"):
            raise DestinosInvalidos("destinos.json: 'ventas' debe declarar 'dominio_interno'")
        for persona in v.get("equipo", []):
            if "@" not in str(persona.get("email", "")):
                raise DestinosInvalidos(f"destinos.json: el rol '{persona.get('rol')}' no tiene un correo valido")
    for p in d["privadas"]:
        if p not in d["carpetas"]:
            raise DestinosInvalidos(f"destinos.json: la carpeta privada '{p}' no existe")
    return d


def fijar_unidad(nombre_unidad, id_unidad=None):
    d = validar_destinos(_cargar_destinos())
    dato = {
        "nombre_unidad": nombre_unidad,
        "id_unidad": id_unidad or d["unidad"].get("id"),
        "cliente_id": d["cliente"],
        "fijada": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    os.makedirs(base(), exist_ok=True)
    with open(_ruta_unidad_activa(), "w", encoding="utf-8") as f:
        json.dump(dato, f, ensure_ascii=False, indent=2)
    return dato


def texto_confirmacion(programada=False):
    a = unidad_activa()
    cliente = a.get("cliente_id") or validar_destinos(_cargar_destinos())["cliente"]
    if programada:
        return (f"Unidad {a['nombre_unidad']}, cliente {cliente}. Confirmacion automatica de corrida "
                "programada, sin intervencion humana: se registra y se continua.")
    return (f"Unidad {a['nombre_unidad']}, cliente {cliente}. Trabajo el resto de esta corrida en esta "
            "unidad y con este cliente: confirmamelo, o dime ahora la unidad compartida correcta.")


def cliente_id():
    return validar_destinos(_cargar_destinos())["cliente"]


def base_cliente():
    ruta = os.path.join(base(), cliente_id())
    os.makedirs(ruta, exist_ok=True)
    return ruta


def destino(clave, para_publicar=False):
    """Carpeta de Drive por clave logica. Las privadas nunca se publican."""
    d = validar_destinos(_cargar_destinos())
    if clave not in d["carpetas"]:
        raise DestinosInvalidos(f"carpeta desconocida: '{clave}'")
    if para_publicar and clave in d["privadas"]:
        raise DestinosInvalidos(f"'{clave}' es privada: no se publica en otra carpeta ni se copia a la bitacora")
    return d["carpetas"][clave]


def ruta_contrato(nombre):
    ruta = os.path.join(base_cliente(), "trabajo", "contratos")
    os.makedirs(ruta, exist_ok=True)
    return os.path.join(ruta, nombre if nombre.endswith(".json") else nombre + ".json")


def verificar_coherencia(contrato):
    """El contrato debe ser del cliente activo."""
    activo = cliente_id()
    if contrato.get("cliente") != activo:
        raise IncoherenciaDeUnidad(
            f"El contrato es del cliente '{contrato.get('cliente')}' y la unidad activa es de '{activo}'. "
            "No se mezclan datos entre clientes: detente y confirma la unidad."
        )
    return True


def escribir_manifiesto(items):
    """_publicar.json: lo unico que se sube a Drive. items: [{ruta_local, carpeta, nombre}]."""
    salida = []
    for it in items:
        c = destino(it["carpeta"], para_publicar=True)
        salida.append({"ruta_local": it["ruta_local"], "carpeta": it["carpeta"],
                       "carpeta_id": c["id"], "nombre": it["nombre"], "estado": "pendiente"})
    ruta = os.path.join(base_cliente(), "_publicar.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"cliente": cliente_id(), "archivos": salida}, f, ensure_ascii=False, indent=2)
    return ruta


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "estado"
    try:
        if cmd == "estado":
            print(json.dumps(unidad_activa(), ensure_ascii=False, indent=2))
        elif cmd == "confirmacion":
            print(texto_confirmacion(programada="--programada" in sys.argv))
        elif cmd == "validar-destinos":
            validar_destinos(_cargar_destinos())
            print("destinos.json valido")
        else:
            print("uso: espacio.py [estado|confirmacion [--programada]|validar-destinos]")
            sys.exit(2)
    except (UnidadNoResuelta, DestinosInvalidos, IncoherenciaDeUnidad) as e:
        print(f"ERROR: {e}")
        sys.exit(1)
