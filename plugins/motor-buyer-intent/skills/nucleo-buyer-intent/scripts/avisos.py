#!/usr/bin/env python3
"""Avisos directos al area comercial en los puntos de intervencion.

Regla: en todo punto donde ventas interviene o verifica, la skill genera un aviso y la sesion lo envia.
La corrida espera la respuesta para continuar. Este modulo no envia: arma el aviso, decide el destinatario,
calcula plazos y deja el manifiesto que la sesion envia con el conector de Google Chat o de correo.
"""
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
CATALOGO = os.path.join(AQUI, "..", "references", "puntos-de-intervencion.json")
sys.path.insert(0, AQUI)
import espacio  # noqa: E402
from valida_contrato import TELEFONO  # noqa: E402


def cargar_catalogo():
    with open(CATALOGO, encoding="utf-8") as f:
        return {p["id"]: p for p in json.load(f)["puntos"]}


def punto(punto_id):
    c = cargar_catalogo()
    if punto_id not in c:
        raise KeyError(f"punto de intervencion desconocido: {punto_id}")
    return c[punto_id]


def sumar_dias_habiles(desde, n):
    """Suma n dias habiles (lunes a viernes). No incluye festivos: si hay uno, se cuenta como habil."""
    d = desde
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def _equipo(destinos):
    return (destinos.get("ventas") or {}).get("equipo", [])


def _por_rol(destinos, rol):
    for p in _equipo(destinos):
        if p.get("rol") == rol and not str(p.get("email", "")).lower().startswith("completar"):
            return p
    return None


def es_interno(email, destinos):
    dom = (destinos.get("ventas") or {}).get("dominio_interno")
    return bool(dom) and str(email).lower().endswith("@" + dom.lower())


def destinatario(punto_id, destinos, dueno_email=None):
    """Devuelve (destinatario o None, nota). El correo nunca se adivina."""
    rol = punto(punto_id)["destinatario_rol"]
    if rol == "dueno_cuenta":
        if dueno_email:
            conocido = next((p for p in _equipo(destinos) if str(p.get("email", "")).lower() == dueno_email.lower()), None)
            return (conocido or {"rol": "dueno_cuenta", "email": dueno_email, "canal": "google_chat"}), "dueno de la cuenta en el CRM"
        alt = _por_rol(destinos, "coordinador_ventas")
        return alt, "la cuenta no tiene dueno en el CRM: se avisa al coordinador de ventas" if alt else "sin dueno ni coordinador declarados"
    p = _por_rol(destinos, rol)
    return p, (f"rol {rol}" if p else f"el rol {rol} no esta declarado en destinos.json")


EXTRA_TEXTO = {
    "lista-lunes": ("El modo de contacto de cada cuenta es una recomendacion y puedes cambiarlo. Cada cuenta llega con un contacto "
                    "sugerido (nombre, cargo y canales disponibles) o con el motivo por el que no se localizo a nadie. "
                    "El correo o el telefono llegan con la ficha, solo de las cuentas que apruebes."),
    "contacto-pendiente": ("No tengo una persona con un canal directo (correo, telefono o perfil) en esta cuenta. Si conoces a alguien o "
                           "la localizas en LinkedIn, respondeme con su nombre, cargo y el canal; si no, la cuenta pasa a observacion."),
    "modo-personal": ("El modo personal es una recomendacion y puedes cambiarlo. Si lo mantienes, el mensaje lo envias tu desde "
                      "tu cuenta; te dejo un borrador y, si hay una persona conocida con telefono, un guion de apertura para llamarla."),
}


def _cuerpo(p, cuenta_txt, resumen, extra, enlace_ficha, vence):
    cuerpo = (f"Hola. Necesito tu intervencion en el proceso Buyer Intent: {p['titulo_completo']}.{cuenta_txt} "
              f"{resumen.strip()} {extra} ").replace("  ", " ").rstrip() + " "
    if enlace_ficha:
        cuerpo += f"Detalle: {enlace_ficha} "
    cuerpo += (f"Responde en este mismo mensaje con tu decision (aprobada, ajustes, pausar o continuar) antes del "
               f"{vence.isoformat()}. El proceso de esa cuenta espera tu respuesta.")
    return cuerpo


def crear_aviso(punto_id, destinos, hoy=None, cuenta_id=None, dueno_email=None, resumen="",
                enlace_ficha=None, programada=False, contacto_texto=None):
    """contacto_texto: frase de `contactos.texto_aviso` con el contacto sugerido. Viaja solo en el mensaje que se envia
    (`_mensaje_envio`, que ira al manifiesto local). El aviso que se sube a 06-estado no lleva nombres de personas."""
    hoy = hoy or date.today()
    p = punto(punto_id)
    dest, nota = destinatario(punto_id, destinos, dueno_email)
    vence = sumar_dias_habiles(hoy, p["plazo_dias_habiles"])
    cuenta_txt = f" Cuenta: {cuenta_id}." if cuenta_id else ""
    extra = EXTRA_TEXTO.get(punto_id, "")
    cuerpo = _cuerpo(p, cuenta_txt, resumen, extra, enlace_ficha, vence)
    cuerpo_envio = _cuerpo(p, cuenta_txt, f"{resumen.strip()} {contacto_texto or ''}", extra, enlace_ficha, vence)
    if "@" in cuerpo_envio or TELEFONO.search(cuerpo_envio):
        raise ValueError("el aviso no puede llevar correos ni telefonos de personas de la empresa prospecto")
    interno = bool(dest) and es_interno(dest["email"], destinos)
    estado = "pendiente" if dest else "sin_contacto"
    ahora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    aviso = {
        "cliente": espacio.cliente_id(),
        "aviso_id": f"{hoy.isoformat()}-{punto_id}-{cuenta_id or 'general'}",
        "punto": punto_id, "titulo_completo": p["titulo_completo"], "cuenta_id": cuenta_id,
        "creado": ahora, "programada": programada, "destinatario": dest, "mensaje": cuerpo,
        "plazo_vence": vence.isoformat(), "al_vencer": p["al_vencer"],
        "envio": {"modo": "automatico" if interno else "con_aprobacion", "estado": estado,
                  "enviado_en": None, "referencia_mensaje": None},
        "respuesta": {"estado": "esperando"},
        "escalamiento": {"estado": "no_aplica", "a_quien": None},
        "_nota_destinatario": nota,
    }
    if contacto_texto:
        aviso["_mensaje_envio"] = cuerpo_envio
    return aviso


def aviso_para_subir(aviso):
    """Lo que se guarda en 06-estado: sin campos internos y sin la frase del contacto sugerido."""
    return {k: v for k, v in aviso.items() if not k.startswith("_")}


def registrar_respuesta(aviso, decision, texto, cuando=None):
    aviso["respuesta"] = {"estado": "recibida", "decision": decision, "texto": texto,
                          "cuando": cuando or datetime.now(timezone.utc).isoformat(timespec="seconds")}
    return aviso


def estado_plazo(aviso, hoy=None, destinos=None):
    """Que hacer con un aviso sin respuesta. Devuelve la accion, no la ejecuta."""
    hoy = hoy or date.today()
    if aviso["respuesta"]["estado"] == "recibida":
        return {"accion": "continuar", "motivo": "ventas respondio"}
    if aviso["envio"]["estado"] == "sin_contacto":
        return {"accion": "informar_a_cristian", "motivo": "no hay destinatario declarado: no se adivina el correo"}
    if aviso["envio"]["estado"] != "enviado":
        return {"accion": "enviar", "motivo": "el aviso aun no se envia"}
    vence = date.fromisoformat(aviso["plazo_vence"])
    if hoy <= vence:
        return {"accion": "esperar", "motivo": f"plazo hasta {vence.isoformat()}"}
    esc = aviso["escalamiento"]["estado"]
    if esc == "no_aplica":
        return {"accion": "recordar", "motivo": "plazo vencido: un recordatorio al mismo destinatario"}
    if esc == "recordado":
        if aviso["al_vencer"] == "observacion":
            return {"accion": "pasar_a_observacion", "motivo": "sin respuesta tras el recordatorio: la cuenta pasa a observacion"}
        a = _por_rol(destinos or {}, "escalamiento")
        return {"accion": "escalar", "a_quien": a["email"] if a else None,
                "motivo": "sin respuesta tras el recordatorio: se avisa a la persona de escalamiento"}
    return {"accion": "informar_a_cristian", "motivo": "ya se escalo y sigue sin respuesta"}


def escribir_manifiesto_avisos(avisos):
    """_avisos.json: lo que la sesion envia, local y sin subir a Drive. Los avisos 'con_aprobacion' esperan el visto bueno de Cristian."""
    ruta = os.path.join(espacio.base_cliente(), "_avisos.json")
    limpio = []
    for a in avisos:
        x = aviso_para_subir(a)
        if a.get("_mensaje_envio"):
            x["mensaje"] = a["_mensaje_envio"]  # el manifiesto es local: lleva el contacto sugerido y no se sube
        limpio.append(x)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump({"cliente": espacio.cliente_id(), "avisos": limpio}, f, ensure_ascii=False, indent=2)
    return ruta


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "puntos":
        for p in cargar_catalogo().values():
            print(f"{p['id']}: {p['titulo_completo']} -> {p['destinatario_rol']}, {p['plazo_dias_habiles']} dias habiles")
    else:
        print("uso: avisos.py puntos")
