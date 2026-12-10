#!/usr/bin/env python3
"""Puntaje de cuentas, clasificacion y modo de contacto (metodologia v3, 2026-12-10)."""
import json
import sys

UMBRAL_TRABAJAR = 5
UMBRAL_SEGUNDA = 3
TOPE_FRESCURA_DIAS = 30
VENTANA_APILADAS_DIAS = 14
PAGINAS = {"inicio_politica": 0, "blog": 1, "servicios": 2}


SENALES = ("servicios_o_precios", "visitor_intent", "tres_o_mas_personas", "dos_o_mas_dias")


def contar_senales(paginas, visitor_intent, personas, dias_distintos):
    """Señales de interes de una empresa en la ventana de 14 dias (metodologia v3.1).

    Una señal es un hecho distinto de interes: vio servicios o precios, Visitor Intent activo, tres o mas personas
    distintas, o visitas en dos o mas dias distintos. Dos o mas señales piden modo personal.
    """
    activas = []
    if paginas == "servicios":
        activas.append("servicios_o_precios")
    if visitor_intent:
        activas.append("visitor_intent")
    if personas >= 3:
        activas.append("tres_o_mas_personas")
    if dias_distintos >= 2:
        activas.append("dos_o_mas_dias")
    return len(activas), activas


def puntuar(ajuste_icp, paginas, personas, dias_desde_visita, visitor_intent=False, senales_14d=1):
    if paginas not in PAGINAS:
        raise ValueError(f"paginas debe ser una de {sorted(PAGINAS)}")
    if personas < 1 or dias_desde_visita < 0:
        raise ValueError("personas >= 1 y dias_desde_visita >= 0")
    p_ajuste = 1 if ajuste_icp else 0
    p_paginas = PAGINAS[paginas]
    if visitor_intent:
        p_paginas = max(p_paginas, 1)
    p_personas = 0 if personas == 1 else (1 if personas == 2 else 2)
    if dias_desde_visita <= 14:
        p_recencia = 2
    elif dias_desde_visita <= 30:
        p_recencia = 1
    else:
        p_recencia = 0
    total = p_ajuste + p_paginas + p_personas + p_recencia
    if total >= UMBRAL_TRABAJAR:
        clase = "trabajar"
    elif total >= UMBRAL_SEGUNDA:
        clase = "segunda_prioridad"
    else:
        clase = "observacion"
    tope = False
    if dias_desde_visita > TOPE_FRESCURA_DIAS and clase == "trabajar":
        clase, tope = "segunda_prioridad", True
    modo = "ninguno" if clase == "observacion" else ("personal" if senales_14d >= 2 else "secuencia")
    return {
        "puntaje": total,
        "componentes": {"ajuste": p_ajuste, "paginas": p_paginas, "personas": p_personas, "recencia": p_recencia},
        "clasificacion": clase,
        "tope_frescura_aplicado": tope,
        "modo_contacto": modo,
        "via_rapida_48h": clase == "trabajar",
    }


if __name__ == "__main__":
    # uso: puntaje.py '{"ajuste_icp": true, "paginas": "servicios", "personas": 2, "dias_desde_visita": 6}'
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    print(json.dumps(puntuar(**json.loads(sys.argv[1])), ensure_ascii=False, indent=2))
