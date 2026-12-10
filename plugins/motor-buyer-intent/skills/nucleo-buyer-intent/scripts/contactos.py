#!/usr/bin/env python3
"""Resolucion de contacto: a quien escribir en una cuenta de Buyer Intent.

Buyer Intent entrega empresas, no personas. Este modulo no busca nada por si solo: define los roles objetivo, arma el
enlace de busqueda manual en LinkedIn, deja lista la parte de contacto de la lista de la semana, redacta el texto del
aviso a ventas y decide que datos de personas se depuran. Las busquedas las hace la sesion con HubSpot y busqueda web
sobre fuentes abiertas. LinkedIn nunca se consulta de forma automatica: el enlace es para que una persona lo abra.
"""
import re
import sys
from urllib.parse import quote

ETIQUETA_CANAL = {"correo": "correo", "llamada": "llamada", "linkedin_manual": "LinkedIn"}
ORDEN_TIPO = {"decisor": 0, "influenciador": 1}

# Palabras del item de portafolio -> roles de area que lo recomiendan o lo usan.
ROLES_POR_NECESIDAD = (
    (("shopify", "woocommerce", "ecommerce", "tienda"), ["Jefe de ecommerce", "Gerente comercial"]),
    (("seo", "growth", "contenido", "blog"), ["Jefe de marketing digital", "Jefe de contenidos"]),
    (("apps", "aplicacion", "app", "integracion", "automat"), ["Jefe de tecnologia", "Jefe de operaciones"]),
    (("hubspot", "cms", "wordpress", "sitio", "web", "landing"), ["Jefe de marketing digital", "Jefe de tecnologia"]),
)

DECISORES = {
    "pequena": ["Gerente general", "Fundador o dueño", "Gerente comercial o de marketing"],
    "mediana": ["Gerente de marketing", "Gerente comercial", "Gerente general"],
    "grande": ["Director de marketing", "Director de tecnologia", "Director comercial"],
}
INFLUENCIADORES_BASE = ["Jefe de marketing digital", "Jefe de tecnologia"]


def tamano_empresa(tamano_txt):
    """Clase por numero de empleados: pequena (hasta 50), mediana (hasta 250) o grande. Sin dato, mediana."""
    nums = [int(n.replace(".", "").replace(",", "")) for n in re.findall(r"\d[\d.,]*", tamano_txt or "")]
    if not nums:
        return "mediana"
    n = max(nums)
    return "pequena" if n <= 50 else "mediana" if n <= 250 else "grande"


def roles_objetivo(tamano_txt, necesidades=None):
    """Cargos a buscar, en orden: primero quienes deciden por tamaño, luego jefes de area segun la necesidad."""
    clase = tamano_empresa(tamano_txt)
    infl = []
    for n in necesidades or []:
        texto = str(n).lower()
        for claves, roles in ROLES_POR_NECESIDAD:
            if any(c in texto for c in claves):
                infl += [r for r in roles if r not in infl]
    for r in INFLUENCIADORES_BASE:
        if r not in infl:
            infl.append(r)
    return {"clase": clase, "decisores": DECISORES[clase], "influenciadores": infl[:4]}


def enlace_busqueda_personas(linkedin_empresa_url, rol):
    """Enlace para que una persona busque ese cargo dentro de la pagina de la empresa en LinkedIn.
    Es una ayuda manual: no se abre de forma automatica. Devuelve None si la URL no es una pagina de empresa."""
    m = re.match(r"^(https://(?:[a-z]{2,3}\.)?linkedin\.com/company/[^/?#\s]+)", (linkedin_empresa_url or "").strip())
    if not m:
        return None
    return f"{m.group(1)}/people/?keywords={quote(rol)}"


def _usable(c):
    return not c.get("no_contactar") and bool(c.get("nombre"))


def mejor_candidato(contactos):
    """El contacto que se sugiere primero: decisor antes que influenciador y, a igual tipo, con mas canales."""
    utiles = [c for c in contactos.get("contactos", []) if _usable(c)]
    if not utiles:
        return None
    # Primero quien tiene un canal directo; entre iguales, decisor antes que influenciador y mas canales antes que menos.
    return sorted(utiles, key=lambda c: (not c.get("canal"), ORDEN_TIPO.get(c.get("tipo"), 2), -len(c.get("canal", []))))[0]


def estado_para_lista(contactos, ref):
    """Parte `contacto` de la cuenta en lista-semana. No lleva nombres ni datos de personas."""
    mejor = mejor_candidato(contactos)
    res = contactos.get("resolucion", {})
    if mejor and res.get("estado") == "con_contacto":
        return {"estado": "con_contacto", "canales": list(mejor.get("canal", [])), "contactos_ref": ref}
    if mejor and res.get("estado") == "candidato_sin_canal":
        return {"estado": "candidato_sin_canal", "canales": [], "contactos_ref": ref}
    return {"estado": "sin_contacto_localizado", "canales": [], "contactos_ref": ref,
            "motivo": res.get("motivo", "")}


def texto_aviso(contactos):
    """Frase para el aviso a ventas. Lleva nombre, cargo, tipo, canales y la fuente publica. Nunca correo ni telefono:
    esos datos se quedan en la carpeta privada."""
    mejor = mejor_candidato(contactos)
    res = contactos.get("resolucion", {})
    if mejor and res.get("estado") == "con_contacto":
        canales = ", ".join(ETIQUETA_CANAL[c] for c in mejor.get("canal", []) if c in ETIQUETA_CANAL) or "solo LinkedIn"
        fuente = mejor.get("perfil_linkedin_url") or mejor.get("fuente_url") or ""
        tipo = f" ({mejor['tipo']})" if mejor.get("tipo") else ""
        t = f"Contacto sugerido: {mejor['nombre']}, {mejor['cargo']}{tipo}. Canales disponibles: {canales}."
        if fuente:
            t += f" Fuente: {fuente}."
        return t
    if mejor and res.get("estado") == "candidato_sin_canal":
        fuente = mejor.get("fuente_url") or ""
        t = (f"Candidato sin canal directo: {mejor['nombre']}, {mejor['cargo']}"
             f"{' (' + mejor['tipo'] + ')' if mejor.get('tipo') else ''}. No encontre correo, telefono ni perfil verificables."
             f"{' Fuente: ' + fuente + '.' if fuente else ''}")
        if res.get("busqueda_linkedin_url"):
            t += f" Para buscar su perfil a mano: {res['busqueda_linkedin_url']}."
        return t
    t = f"Sin contacto localizado: {res.get('motivo', 'sin motivo registrado')}."
    if res.get("busqueda_linkedin_url"):
        t += f" Para buscar a mano: {res['busqueda_linkedin_url']}."
    return t


def archivos_a_depurar(lista, aprobadas):
    """Archivos de contactos que se borran de la carpeta privada: los de cuentas que ventas no aprobo.
    `lista` es un lista-semana y `aprobadas` el conjunto de cuenta_id que ventas aprobo."""
    out = []
    for c in lista.get("cuentas", []):
        ref = (c.get("contacto") or {}).get("contactos_ref")
        if ref and c.get("cuenta_id") not in aprobadas:
            out.append(ref)
    return out


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "roles":
        import json
        print(json.dumps(roles_objetivo(sys.argv[2] if len(sys.argv) > 2 else "", sys.argv[3:]), ensure_ascii=False, indent=2))
    else:
        print("uso: contactos.py roles '<tamano>' [necesidad ...]")
