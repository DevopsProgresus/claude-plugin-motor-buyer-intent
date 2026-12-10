#!/usr/bin/env python3
"""Valida un contrato JSON contra su esquema. Uso: valida_contrato.py <tipo> <archivo> [--coherencia]

Usa jsonschema si esta instalado y, si no, un validador minimo propio (type, required, enum,
properties, items, pattern, minimum, maximum, minItems, maxItems, additionalProperties).
Ademas aplica reglas de negocio que un esquema no expresa.
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
ESQUEMAS = os.path.join(AQUI, "..", "references", "esquemas")
# Buzones de la empresa, no de una persona que decide.
CORREOS_GENERICOS = {"info", "informacion", "contacto", "clientes", "cliente", "hola", "hello", "ventas", "soporte",
                     "support", "admin", "servicio", "atencion", "contact", "sales", "comercial", "pqrs", "marketing"}
# Telefonos tipicos (internacional con indicativo o 3-3-4). No toca fechas como 2026-12-14.
TELEFONO = re.compile(r"(?:\+\d{1,3}[\s.-]?)?\b\d{3}[\s.-]\d{3}[\s.-]\d{3,4}\b|\b3\d{9}\b")
TIPOS = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def _tipo_ok(valor, t):
    if t == "integer":
        return isinstance(valor, int) and not isinstance(valor, bool)
    if t == "number":
        return isinstance(valor, (int, float)) and not isinstance(valor, bool)
    return isinstance(valor, TIPOS[t])


def _validar(v, s, ruta, errores):
    t = s.get("type")
    if t:
        ts = t if isinstance(t, list) else [t]
        if not any(_tipo_ok(v, x) for x in ts):
            errores.append(f"{ruta}: debe ser {ts}")
            return
    if "enum" in s and v not in s["enum"]:
        errores.append(f"{ruta}: debe ser uno de {s['enum']}")
    if isinstance(v, str):
        if "pattern" in s and not re.search(s["pattern"], v):
            errores.append(f"{ruta}: no cumple el patron {s['pattern']}")
        if "minLength" in s and len(v) < s["minLength"]:
            errores.append(f"{ruta}: demasiado corto")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if "minimum" in s and v < s["minimum"]:
            errores.append(f"{ruta}: minimo {s['minimum']}")
        if "maximum" in s and v > s["maximum"]:
            errores.append(f"{ruta}: maximo {s['maximum']}")
    if isinstance(v, dict):
        for r in s.get("required", []):
            if r not in v:
                errores.append(f"{ruta}: falta '{r}'")
        props = s.get("properties", {})
        for k, sub in props.items():
            if k in v:
                _validar(v[k], sub, f"{ruta}.{k}", errores)
        if s.get("additionalProperties") is False:
            for k in v:
                if k not in props:
                    errores.append(f"{ruta}: campo no permitido '{k}'")
    if isinstance(v, list):
        if "minItems" in s and len(v) < s["minItems"]:
            errores.append(f"{ruta}: minimo {s['minItems']} elementos")
        if "maxItems" in s and len(v) > s["maxItems"]:
            errores.append(f"{ruta}: maximo {s['maxItems']} elementos")
        if "items" in s:
            for i, x in enumerate(v):
                _validar(x, s["items"], f"{ruta}[{i}]", errores)


def reglas_de_negocio(tipo, d):
    """Reglas que el esquema no expresa."""
    e = []
    if tipo == "plan-toques":
        pol = d.get("politica", {})
        aprobados = [t for t in d.get("toques", []) if t.get("estado") in ("aprobado", "enviado")]
        if aprobados and not pol.get("revision_legal_confirmada"):
            e.append("plan-toques: hay toques aprobados o enviados sin revision_legal_confirmada. "
                     "La politica de contacto la valida Cristian con revision legal antes del primer envio")
        if aprobados and not d.get("aprobaciones"):
            e.append("plan-toques: hay toques aprobados sin aprobaciones registradas")
        for t in d.get("toques", []):
            if t.get("canal") == "linkedin_manual" and t.get("automatizado"):
                e.append(f"plan-toques: el toque {t.get('numero')} de LinkedIn no puede ser automatizado")
        if d.get("modo") == "personal" and any(t.get("canal") == "correo" and t.get("automatizado") for t in d.get("toques", [])):
            e.append("plan-toques: el modo personal no entra a secuencia automatica")
        for t in d.get("toques", []):
            if (d.get("modo") == "personal" or t.get("canal") in ("llamada", "linkedin_manual")) and t.get("ejecutor") != "vendedor":
                e.append(f"plan-toques: el toque {t.get('numero')} lo ejecuta el vendedor desde su cuenta (ejecutor vendedor)")
            if d.get("modo") == "personal" and t.get("numero", 1) > 1 and not str(t.get("contexto_previo", "")).strip():
                e.append(f"plan-toques: el toque {t.get('numero')} en modo personal necesita contexto_previo (lo que paso en el toque anterior)")
    if tipo == "lista-semana":
        a_trabajo = [c for c in d.get("cuentas", []) if c.get("destino") == "trabajar"]
        if len(a_trabajo) > d.get("cupo_max", 10):
            e.append("lista-semana: se pasan a trabajo mas cuentas que el cupo")
        for c in a_trabajo:
            if c.get("tipo_visitante") != "prospecto":
                e.append(f"lista-semana: '{c.get('cuenta_id')}' pasa a trabajo sin ser prospecto")
            if c.get("dueno_crm") and not c.get("aviso_id"):
                e.append(f"lista-semana: '{c.get('cuenta_id')}' tiene dueno en el CRM y pasa a trabajo sin aviso_id al dueno")
            if c.get("confianza_senal") == "baja":
                e.append(f"lista-semana: '{c.get('cuenta_id')}' tiene confianza baja y no puede pasar a trabajo")
            ct = c.get("contacto") or {}
            if ct.get("estado") in (None, "pendiente"):
                e.append(f"lista-semana: '{c.get('cuenta_id')}' pasa a trabajo sin resolver el contacto: debe quedar con_contacto "
                         "o sin_contacto_localizado")
            if ct.get("estado") == "con_contacto" and not (ct.get("canales") and ct.get("contactos_ref")):
                e.append(f"lista-semana: '{c.get('cuenta_id')}' tiene contacto sin canales o sin referencia a la carpeta privada")
            if ct.get("estado") in ("sin_contacto_localizado", "candidato_sin_canal"):
                if ct.get("estado") == "sin_contacto_localizado" and not str(ct.get("motivo", "")).strip():
                    e.append(f"lista-semana: '{c.get('cuenta_id')}' no localizo contacto y no dice por que")
                if ct.get("estado") == "candidato_sin_canal" and not ct.get("contactos_ref"):
                    e.append(f"lista-semana: '{c.get('cuenta_id')}' tiene candidato sin canal y no apunta a la carpeta privada")
                if not ct.get("aviso_id"):
                    e.append(f"lista-semana: '{c.get('cuenta_id')}' no tiene un contacto con canal y no tiene aviso_id a ventas "
                             "(contacto-pendiente): el aviso es obligatorio")
    if tipo == "aviso-ventas":
        if "@" in d.get("mensaje", "") or TELEFONO.search(d.get("mensaje", "")):
            e.append("aviso-ventas: el mensaje no puede llevar correos ni telefonos de personas de la empresa prospecto: "
                     "solo nombre, cargo, canales y fuente publica")
        if d.get("envio", {}).get("estado") == "enviado" and not d.get("destinatario"):
            e.append("aviso-ventas: figura como enviado sin destinatario")
        r = d.get("respuesta", {})
        if r.get("estado") == "recibida" and not (r.get("decision") and r.get("cuando")):
            e.append("aviso-ventas: una respuesta recibida exige decision y fecha")
    if tipo == "contactos":
        res = d.get("resolucion", {})
        cs = d.get("contactos", [])
        for i, c in enumerate(cs):
            quien = c.get("nombre") or f"contacto {i + 1}"
            canal = set(c.get("canal", []))
            if c.get("correo") and "correo" not in canal:
                e.append(f"contactos: '{quien}' tiene correo pero el canal correo no figura")
            if "correo" in canal and not c.get("correo"):
                e.append(f"contactos: '{quien}' dice canal correo y no trae el correo")
            if c.get("telefono") and "llamada" not in canal:
                e.append(f"contactos: '{quien}' tiene telefono pero el canal llamada no figura")
            if "llamada" in canal and not c.get("telefono"):
                e.append(f"contactos: '{quien}' dice canal llamada y no trae el telefono")
            if "linkedin_manual" in canal and not c.get("perfil_linkedin_url"):
                e.append(f"contactos: '{quien}' dice canal LinkedIn y no trae el perfil")
            if c.get("correo") and str(c["correo"]).split("@")[0].lower() in CORREOS_GENERICOS:
                e.append(f"contactos: '{quien}' trae un correo generico ({c['correo'].split('@')[0]}@): no es un contacto de decision")
            if (c.get("correo") or c.get("telefono")) and not c.get("verificacion"):
                e.append(f"contactos: '{quien}' tiene correo o telefono sin verificacion declarada: un dato adivinado no se guarda")
            if not c.get("fuente_url") and not c.get("perfil_linkedin_url") and c.get("fuente") not in ("hubspot", "crm_dominio", "vendedor"):
                e.append(f"contactos: '{quien}' no tiene fuente_url ni perfil: sin fuente no entra")
        utiles = [c for c in cs if c.get("nombre") and not c.get("no_contactar")]
        if res.get("estado") in ("con_contacto", "candidato_sin_canal"):
            if not res.get("dominio_confirmado"):
                e.append("contactos: no se asignan personas a una empresa sin dominio confirmado con Buyer Intent")
            if not utiles:
                e.append(f"contactos: la resolucion dice {res.get('estado')} y no hay ningun contacto con nombre y contactable")
            for c in utiles:
                if not c.get("tipo"):
                    e.append(f"contactos: '{c['nombre']}' no dice si es decisor o influenciador")
            con_canal = [c for c in utiles if c.get("canal")]
            if res.get("estado") == "con_contacto" and utiles and not con_canal:
                e.append("contactos: con_contacto exige al menos un canal directo; sin canal la resolucion es candidato_sin_canal")
            if res.get("estado") == "candidato_sin_canal" and con_canal:
                e.append("contactos: hay un contacto con canal directo: la resolucion es con_contacto")
        if res.get("estado") == "sin_contacto_localizado":
            if utiles:
                e.append("contactos: la resolucion dice sin_contacto_localizado pero hay contactos utiles")
            if not str(res.get("motivo", "")).strip():
                e.append("contactos: sin_contacto_localizado exige el motivo")
            if len(set(res.get("fuentes_consultadas", []))) < 2:
                e.append("contactos: antes de declarar que no hay contacto se consultan al menos dos fuentes distintas")
    if tipo == "estado-corrida":
        for p in d.get("pasos", []):
            if p.get("estado") == "esperando_ventas" and not p.get("aviso_id"):
                e.append(f"estado-corrida: el paso '{p.get('skill')}' espera a ventas sin aviso_id: el aviso es obligatorio")
            if p.get("puerta") in ("aprobacion_dueno_cuenta", "confirmacion_ventas", "aviso_ventas") and not p.get("aviso_id"):
                e.append(f"estado-corrida: el paso '{p.get('skill')}' tiene una puerta de ventas sin aviso_id")
    if tipo == "plan-hubspot":
        for o in d.get("objetos", []):
            if o.get("estado") in ("creado", "verificado") and not o.get("fuente_doc_url"):
                e.append(f"plan-hubspot: '{o.get('nombre')}' no cita la documentacion oficial que verifico el paso")
            if o.get("estado") in ("creado", "verificado") and not o.get("aprobado_por"):
                e.append(f"plan-hubspot: '{o.get('nombre')}' se creo sin aprobacion registrada")
    return e


def validar(tipo, d, coherencia=False):
    ruta = os.path.join(ESQUEMAS, f"{tipo}.schema.json")
    if not os.path.exists(ruta):
        return [f"no existe el esquema '{tipo}'"]
    with open(ruta, encoding="utf-8") as f:
        esquema = json.load(f)
    errores = []
    try:
        import jsonschema  # type: ignore
        for er in jsonschema.Draft7Validator(esquema).iter_errors(d):
            errores.append(f"{'.'.join(str(p) for p in er.absolute_path) or '$'}: {er.message}")
    except ImportError:
        _validar(d, esquema, "$", errores)
    if not errores:
        errores += reglas_de_negocio(tipo, d)
    if coherencia and not errores:
        sys.path.insert(0, AQUI)
        import espacio
        try:
            espacio.verificar_coherencia(d)
        except Exception as ex:
            errores.append(str(ex))
    return errores


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        print(__doc__)
        sys.exit(2)
    with open(args[1], encoding="utf-8") as f:
        dato = json.load(f)
    errs = validar(args[0], dato, coherencia="--coherencia" in sys.argv)
    if errs:
        print("INVALIDO")
        for x in errs:
            print(" -", x)
        sys.exit(1)
    print("VALIDO")
