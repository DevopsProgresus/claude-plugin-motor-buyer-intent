import json, os, sys, tempfile, unittest
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import espacio, puntaje, avisos, valida_contrato as vc
from datetime import date

DEST = {
    "cliente": "acme", "unidad": {"nombre": "Acme-Marketing", "id": "u1"},
    "carpetas": {k: {"id": "id-" + k} for k in espacio.CARPETAS_OBLIGATORIAS},
    "privadas": ["07-privado"],
}


class TestPuntaje(unittest.TestCase):
    def test_alto(self):
        r = puntaje.puntuar(True, "servicios", 3, 5)
        self.assertEqual(r["puntaje"], 7)
        self.assertEqual(r["clasificacion"], "trabajar")
        self.assertTrue(r["via_rapida_48h"])

    def test_tope_frescura(self):
        r = puntaje.puntuar(True, "servicios", 3, 45)
        self.assertEqual(r["puntaje"], 5)
        self.assertEqual(r["clasificacion"], "segunda_prioridad")
        self.assertTrue(r["tope_frescura_aplicado"])
        self.assertFalse(r["via_rapida_48h"])

    def test_modo_personal_por_senales_apiladas(self):
        r = puntaje.puntuar(True, "blog", 2, 10, senales_14d=2)
        self.assertEqual(r["modo_contacto"], "personal")

    def test_observacion_sin_modo(self):
        r = puntaje.puntuar(False, "inicio_politica", 1, 60)
        self.assertEqual(r["clasificacion"], "observacion")
        self.assertEqual(r["modo_contacto"], "ninguno")

    def test_visitor_intent_suma_en_paginas(self):
        r = puntaje.puntuar(True, "inicio_politica", 1, 20, visitor_intent=True)
        self.assertEqual(r["componentes"]["paginas"], 1)


class TestEspacio(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.environ["BI_ESPACIO"] = self.tmp
        os.environ.pop("BI_UNIDAD", None)

    def _destinos(self, d=DEST):
        with open(os.path.join(self.tmp, "destinos.json"), "w") as f:
            json.dump(d, f)

    def test_sin_unidad_pregunta(self):
        with self.assertRaises(espacio.UnidadNoResuelta):
            espacio.unidad_activa()

    def test_sin_destinos_se_detiene(self):
        with self.assertRaises(espacio.DestinosInvalidos):
            espacio.fijar_unidad("Acme-Marketing")

    def test_fijar_y_confirmar(self):
        self._destinos()
        espacio.fijar_unidad("Acme-Marketing")
        self.assertIn("cliente acme", espacio.texto_confirmacion())
        self.assertIn("Confirmacion automatica", espacio.texto_confirmacion(programada=True))
        self.assertTrue(espacio.base_cliente().endswith("acme"))

    def test_plantilla_sin_completar_falla(self):
        d = json.loads(json.dumps(DEST))
        d["carpetas"]["02-fichas"]["id"] = "COMPLETAR"
        self._destinos(d)
        with self.assertRaises(espacio.DestinosInvalidos):
            espacio.fijar_unidad("x")

    def test_privada_no_se_publica(self):
        self._destinos()
        espacio.fijar_unidad("Acme-Marketing")
        with self.assertRaises(espacio.DestinosInvalidos):
            espacio.destino("07-privado", para_publicar=True)
        with self.assertRaises(espacio.DestinosInvalidos):
            espacio.escribir_manifiesto([{"ruta_local": "a", "carpeta": "07-privado", "nombre": "a.json"}])
        self.assertTrue(os.path.exists(espacio.escribir_manifiesto([{"ruta_local": "a", "carpeta": "02-fichas", "nombre": "a.json"}])))

    def test_incoherencia_entre_clientes(self):
        self._destinos()
        espacio.fijar_unidad("Acme-Marketing")
        with self.assertRaises(espacio.IncoherenciaDeUnidad):
            espacio.verificar_coherencia({"cliente": "otro"})


class TestContratos(unittest.TestCase):
    def test_destinos_valido(self):
        self.assertEqual(vc.validar("destinos", DEST), [])

    def test_lista_con_cliente_no_prospecto_falla(self):
        d = {"cliente": "acme", "semana": "2026-12-14", "generada": "2026-12-14T08:00:00", "cupo_max": 10,
             "cuentas": [{"cuenta_id": "negozia", "nombre": "Negozia", "dominio": "negoziacf.com",
                          "tipo_visitante": "cliente_usuario", "clasificacion": "trabajar", "destino": "trabajar",
                          "ultima_visita": "2026-10-29", "confianza_senal": "alta"}],
             "resumen": {"leidas": 1, "validas": 0, "a_trabajo": 1}}
        self.assertTrue(any("sin ser prospecto" in e for e in vc.validar("lista-semana", d)))

    def test_plan_toques_aprobado_sin_revision_legal_falla(self):
        d = {"cliente": "acme", "cuenta_id": "cuenta-x", "modo": "secuencia",
             "toques": [{"numero": 1, "dia": 0, "canal": "correo", "contacto_cargo": "Gerente", "texto": "Hola, tema de interes", "estado": "aprobado"}],
             "politica": {"baja_incluida": True, "explica_por_que_se_escribe": True, "revision_legal_confirmada": False},
             "aprobaciones": [{"quien": "Cristian", "cuando": "2026-12-14T09:00:00"}]}
        self.assertTrue(any("revision_legal" in e for e in vc.validar("plan-toques", d)))
        d["politica"]["revision_legal_confirmada"] = True
        self.assertEqual(vc.validar("plan-toques", d), [])

    def test_modo_personal_lo_ejecuta_el_vendedor_con_contexto(self):
        base = {"cliente": "acme", "cuenta_id": "cuenta-x", "modo": "personal",
                "politica": {"baja_incluida": True, "explica_por_que_se_escribe": True, "revision_legal_confirmada": False}}
        t1 = {"numero": 1, "dia": 0, "canal": "llamada", "contacto_cargo": "Gerente", "texto": "Guion de apertura breve", "estado": "borrador", "ejecutor": "vendedor"}
        t2 = {"numero": 2, "dia": 1, "canal": "correo", "contacto_cargo": "Gerente", "texto": "Seguimiento tras la llamada", "estado": "borrador", "ejecutor": "vendedor"}
        d = dict(base, toques=[t1, t2])
        self.assertTrue(any("contexto_previo" in e for e in vc.validar("plan-toques", d)))
        t2["contexto_previo"] = "Pidio ver precios de sitio en HubSpot"
        self.assertEqual(vc.validar("plan-toques", d), [])
        t1["ejecutor"] = "hubspot"
        self.assertTrue(any("ejecuta el vendedor" in e for e in vc.validar("plan-toques", d)))

    def test_aviso_modo_personal_aclara_que_es_recomendacion(self):
        a = avisos.crear_aviso("modo-personal", DEST_V, hoy=date(2026, 12, 14))
        self.assertIn("recomendacion", a["mensaje"])
        self.assertIn("desde tu cuenta", a["mensaje"])

    def test_plan_hubspot_creado_sin_fuente_falla(self):
        d = {"cliente": "acme", "generado": "2026-12-14T09:00:00", "campana": {"nombre": "BI"},
             "objetos": [{"tipo": "campana", "nombre": "BI", "estado": "creado", "via": "herramienta_hubspot", "aprobado_por": "Cristian"}]}
        self.assertTrue(any("documentacion oficial" in e for e in vc.validar("plan-hubspot", d)))

    def test_campo_faltante(self):
        self.assertTrue(vc.validar("informe-ciclo", {"cliente": "acme"}))



DEST_V = dict(DEST, ventas={"dominio_interno": "progresus.co", "equipo": [
    {"rol": "coordinador_ventas", "nombre": "Coord", "email": "coord@progresus.co", "canal": "google_chat"},
    {"rol": "escalamiento", "nombre": "Jefe", "email": "jefe@progresus.co", "canal": "google_chat"}]})


class TestAvisos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.environ["BI_ESPACIO"] = self.tmp
        os.environ.pop("BI_UNIDAD", None)
        with open(os.path.join(self.tmp, "destinos.json"), "w") as f:
            json.dump(DEST_V, f)
        espacio.fijar_unidad("Acme-Marketing")

    def test_todo_punto_tiene_titulo_y_destinatario_rol(self):
        for p in avisos.cargar_catalogo().values():
            self.assertTrue(len(p["titulo_completo"]) > 10)
            self.assertTrue(p["espera_respuesta"])

    def test_aviso_a_dueno_interno_es_automatico_y_valido(self):
        a = avisos.crear_aviso("aprobar-secuencia", DEST_V, hoy=date(2026, 12, 10), cuenta_id="cuenta-x",
                               dueno_email="ana@progresus.co", resumen="Puntaje 6, tema de interes: sitio web.")
        self.assertEqual(a["envio"]["modo"], "automatico")
        self.assertEqual(a["plazo_vence"], "2026-12-14")
        a.pop("_nota_destinatario")
        self.assertEqual(vc.validar("aviso-ventas", a), [])

    def test_destinatario_externo_exige_aprobacion(self):
        a = avisos.crear_aviso("aprobar-secuencia", DEST_V, hoy=date(2026, 12, 10), cuenta_id="c-x", dueno_email="x@otra.com")
        self.assertEqual(a["envio"]["modo"], "con_aprobacion")

    def test_sin_dueno_va_al_coordinador(self):
        a = avisos.crear_aviso("cuenta-con-dueno", DEST_V, hoy=date(2026, 12, 10), cuenta_id="c-x")
        self.assertEqual(a["destinatario"]["email"], "coord@progresus.co")

    def test_rol_sin_declarar_no_adivina_correo(self):
        a = avisos.crear_aviso("cliente-usuario", DEST_V, hoy=date(2026, 12, 10), cuenta_id="c-x")
        self.assertIsNone(a["destinatario"])
        self.assertEqual(a["envio"]["estado"], "sin_contacto")
        self.assertEqual(avisos.estado_plazo(a)["accion"], "informar_a_cristian")

    def test_aviso_no_lleva_datos_de_personas(self):
        with self.assertRaises(ValueError):
            avisos.crear_aviso("lista-lunes", DEST_V, resumen="Contacto: juan@empresa.com")

    def test_plazo_recordatorio_escalamiento(self):
        a = avisos.crear_aviso("aprobar-secuencia", DEST_V, hoy=date(2026, 12, 10), cuenta_id="c-x", dueno_email="a@progresus.co")
        a["envio"]["estado"] = "enviado"
        self.assertEqual(avisos.estado_plazo(a, hoy=date(2026, 12, 11))["accion"], "esperar")
        self.assertEqual(avisos.estado_plazo(a, hoy=date(2026, 12, 15))["accion"], "recordar")
        a["escalamiento"]["estado"] = "recordado"
        r = avisos.estado_plazo(a, hoy=date(2026, 12, 16), destinos=DEST_V)
        self.assertEqual((r["accion"], r["a_quien"]), ("escalar", "jefe@progresus.co"))
        b = avisos.crear_aviso("cuenta-con-dueno", DEST_V, hoy=date(2026, 12, 10), cuenta_id="c-y", dueno_email="a@progresus.co")
        b["envio"]["estado"] = "enviado"; b["escalamiento"]["estado"] = "recordado"
        self.assertEqual(avisos.estado_plazo(b, hoy=date(2026, 12, 30))["accion"], "pasar_a_observacion")

    def test_respuesta_permite_continuar(self):
        a = avisos.crear_aviso("lista-lunes", DEST_V, hoy=date(2026, 12, 10))
        avisos.registrar_respuesta(a, "aprobada", "ok")
        self.assertEqual(avisos.estado_plazo(a)["accion"], "continuar")

    def test_corrida_esperando_ventas_exige_aviso(self):
        d = {"cliente": "acme", "corrida_id": "c1", "tipo": "semanal", "iniciada": "2026-12-14T08:00:00", "programada": True,
             "pasos": [{"skill": "copy-de-toques", "estado": "esperando_ventas", "puerta": "aviso_ventas"}]}
        self.assertTrue(any("aviso" in e for e in vc.validar("estado-corrida", d)))
        d["pasos"][0]["aviso_id"] = "2026-12-14-aprobar-secuencia-c-x"
        self.assertEqual(vc.validar("estado-corrida", d), [])

    def test_cuenta_con_dueno_sin_aviso_no_pasa(self):
        d = {"cliente": "acme", "semana": "2026-12-14", "generada": "2026-12-14T08:00:00", "cupo_max": 10,
             "cuentas": [{"cuenta_id": "c-x", "nombre": "X", "dominio": "x.com", "tipo_visitante": "prospecto",
                          "clasificacion": "trabajar", "destino": "trabajar", "ultima_visita": "2026-12-12",
                          "confianza_senal": "alta", "dueno_crm": "ana@progresus.co"}],
             "resumen": {"leidas": 1, "validas": 1, "a_trabajo": 1}}
        self.assertTrue(any("aviso_id" in e for e in vc.validar("lista-semana", d)))

    def test_destinos_con_ventas_valido(self):
        self.assertEqual(vc.validar("destinos", DEST_V), [])
        espacio.validar_destinos(DEST_V)

class TestSenales(unittest.TestCase):
    def test_contar(self):
        import puntaje
        n, a = puntaje.contar_senales("servicios", False, 3, 1)
        self.assertEqual(n, 2)
        self.assertIn("tres_o_mas_personas", a)
        self.assertEqual(puntaje.contar_senales("blog", False, 1, 1)[0], 0)
        self.assertEqual(puntaje.contar_senales("servicios", True, 3, 2)[0], 4)


class TestContactos(unittest.TestCase):
    def _cont(self, **kw):
        d = {"cliente": "acme", "cuenta_id": "c-x",
             "contactos": [{"nombre": "Ana Perez", "cargo": "Gerente de marketing", "tipo": "decisor", "fuente": "publica",
                            "fuente_url": "https://empresa.com/equipo", "canal": ["linkedin_manual"],
                            "perfil_linkedin_url": "https://www.linkedin.com/in/ana-perez", "no_contactar": False}],
             "resolucion": {"estado": "con_contacto", "fuentes_consultadas": ["crm_dominio", "web_publica"], "dominio_confirmado": True}}
        d.update(kw)
        return d

    def test_contacto_valido(self):
        self.assertEqual(vc.validar("contactos", self._cont()), [])

    def test_correo_adivinado_no_se_guarda(self):
        d = self._cont()
        d["contactos"][0].update({"correo": "ana@empresa.com", "canal": ["correo", "linkedin_manual"]})
        self.assertTrue(any("verificacion" in e for e in vc.validar("contactos", d)))
        d["contactos"][0]["verificacion"] = "publico_en_sitio"
        self.assertEqual(vc.validar("contactos", d), [])

    def test_canal_sin_dato_falla(self):
        d = self._cont()
        d["contactos"][0]["canal"] = ["correo"]
        self.assertTrue(any("no trae el correo" in e for e in vc.validar("contactos", d)))

    def test_sin_contacto_exige_motivo_y_dos_fuentes(self):
        d = self._cont(contactos=[], resolucion={"estado": "sin_contacto_localizado", "fuentes_consultadas": ["crm_dominio"], "dominio_confirmado": True})
        errs = vc.validar("contactos", d)
        self.assertTrue(any("motivo" in e for e in errs))
        self.assertTrue(any("dos fuentes" in e for e in errs))
        d["resolucion"].update({"motivo": "sitio sin pagina de equipo", "fuentes_consultadas": ["crm_dominio", "web_publica"]})
        self.assertEqual(vc.validar("contactos", d), [])

    def test_con_contacto_sin_nadie_contactable_falla(self):
        d = self._cont()
        d["contactos"][0]["no_contactar"] = True
        self.assertTrue(any("ningun contacto" in e for e in vc.validar("contactos", d)))

    def test_falta_resolucion(self):
        d = self._cont()
        del d["resolucion"]
        self.assertTrue(vc.validar("contactos", d))

    def _lista(self, contacto):
        c = {"cuenta_id": "c-x", "nombre": "X", "dominio": "x.com", "tipo_visitante": "prospecto",
             "clasificacion": "trabajar", "destino": "trabajar", "ultima_visita": "2026-12-12", "confianza_senal": "alta"}
        if contacto is not None:
            c["contacto"] = contacto
        return {"cliente": "acme", "semana": "2026-12-14", "generada": "2026-12-14T08:00:00", "cupo_max": 10,
                "cuentas": [c], "resumen": {"leidas": 1, "validas": 1, "a_trabajo": 1}}

    def test_cuenta_a_trabajo_sin_contacto_resuelto_no_pasa(self):
        self.assertTrue(any("sin resolver el contacto" in e for e in vc.validar("lista-semana", self._lista(None))))
        self.assertTrue(any("sin resolver el contacto" in e for e in vc.validar("lista-semana", self._lista({"estado": "pendiente"}))))

    def test_cuenta_con_contacto_pasa_y_sin_contacto_exige_aviso(self):
        ok = {"estado": "con_contacto", "canales": ["linkedin_manual"], "contactos_ref": "contactos-c-x.json"}
        self.assertEqual(vc.validar("lista-semana", self._lista(ok)), [])
        sin = {"estado": "sin_contacto_localizado", "canales": [], "contactos_ref": None, "motivo": "no hay equipo publico"}
        self.assertTrue(any("aviso_id" in e for e in vc.validar("lista-semana", self._lista(sin))))
        sin["aviso_id"] = "2026-12-14-contacto-pendiente-c-x"
        self.assertEqual(vc.validar("lista-semana", self._lista(sin)), [])

    def test_lista_no_admite_nombres_de_personas(self):
        ok = {"estado": "con_contacto", "canales": ["correo"], "contactos_ref": "c.json", "nombre": "Ana"}
        self.assertTrue(vc.validar("lista-semana", self._lista(ok)))

    def test_roles_por_tamano_y_necesidad(self):
        import contactos as ct
        self.assertEqual(ct.tamano_empresa("11-50 empleados"), "pequena")
        self.assertEqual(ct.tamano_empresa("201-500 empleados"), "grande")
        self.assertEqual(ct.tamano_empresa(""), "mediana")
        r = ct.roles_objetivo("11-50 empleados", ["Tienda Shopify"])
        self.assertEqual(r["decisores"][0], "Gerente general")
        self.assertEqual(r["influenciadores"][0], "Jefe de ecommerce")

    def test_enlace_de_busqueda_solo_para_paginas_de_empresa(self):
        import contactos as ct
        e = ct.enlace_busqueda_personas("https://www.linkedin.com/company/acme-sas/about/", "Gerente comercial")
        self.assertEqual(e, "https://www.linkedin.com/company/acme-sas/people/?keywords=Gerente%20comercial")
        self.assertIsNone(ct.enlace_busqueda_personas("https://www.linkedin.com/in/ana", "Gerente"))
        self.assertIsNone(ct.enlace_busqueda_personas("https://otra.com/company/acme", "Gerente"))

    def test_texto_de_aviso_sin_correo_ni_telefono(self):
        import contactos as ct
        d = self._cont()
        d["contactos"][0].update({"correo": "ana@empresa.com", "telefono": "300 123 4567",
                                  "canal": ["correo", "llamada", "linkedin_manual"], "verificacion": "publico_en_sitio"})
        t = ct.texto_aviso(d)
        self.assertIn("Ana Perez", t)
        self.assertIn("Gerente de marketing", t)
        self.assertNotIn("@", t)
        self.assertFalse(vc.TELEFONO.search(t))
        self.assertEqual(ct.estado_para_lista(d, "contactos-c-x.json")["canales"], ["correo", "llamada", "linkedin_manual"])

    def test_texto_sin_contacto_trae_motivo_y_enlace(self):
        import contactos as ct
        d = self._cont(contactos=[], resolucion={"estado": "sin_contacto_localizado", "motivo": "sitio sin equipo",
                       "fuentes_consultadas": ["crm_dominio", "web_publica"], "dominio_confirmado": True,
                       "busqueda_linkedin_url": "https://www.linkedin.com/company/acme/people/?keywords=Gerente"})
        t = ct.texto_aviso(d)
        self.assertIn("sitio sin equipo", t)
        self.assertIn("linkedin.com/company/acme", t)

    def test_decisor_va_antes_que_influenciador(self):
        import contactos as ct
        d = self._cont()
        d["contactos"].insert(0, {"nombre": "Luis Gomez", "cargo": "Jefe de tecnologia", "tipo": "influenciador",
                                  "fuente": "publica", "fuente_url": "https://e.com", "canal": ["linkedin_manual"],
                                  "perfil_linkedin_url": "https://www.linkedin.com/in/luis", "no_contactar": False})
        self.assertEqual(ct.mejor_candidato(d)["nombre"], "Ana Perez")

    def test_candidato_sin_canal(self):
        d = self._cont()
        d["contactos"][0].update({"canal": [], "perfil_linkedin_url": None})
        del d["contactos"][0]["perfil_linkedin_url"]
        errs = vc.validar("contactos", d)
        self.assertTrue(any("sin canal la resolucion es candidato_sin_canal" in e for e in errs))
        d["resolucion"]["estado"] = "candidato_sin_canal"
        self.assertEqual(vc.validar("contactos", d), [])
        d["contactos"][0].update({"canal": ["linkedin_manual"], "perfil_linkedin_url": "https://www.linkedin.com/in/ana"})
        self.assertTrue(any("es con_contacto" in e for e in vc.validar("contactos", d)))

    def test_candidato_sin_canal_en_la_lista_exige_aviso(self):
        c = {"estado": "candidato_sin_canal", "canales": [], "contactos_ref": "contactos-c-x.json"}
        self.assertTrue(any("aviso_id" in e for e in vc.validar("lista-semana", self._lista(c))))
        c["aviso_id"] = "2026-12-14-contacto-pendiente-c-x"
        self.assertEqual(vc.validar("lista-semana", self._lista(c)), [])

    def test_texto_de_candidato_sin_canal(self):
        import contactos as ct
        d = self._cont()
        d["contactos"][0].update({"canal": []})
        del d["contactos"][0]["perfil_linkedin_url"]
        d["resolucion"]["estado"] = "candidato_sin_canal"
        t = ct.texto_aviso(d)
        self.assertIn("Candidato sin canal directo: Ana Perez", t)
        self.assertEqual(ct.estado_para_lista(d, "c.json")["estado"], "candidato_sin_canal")

    def test_sin_dominio_confirmado_no_se_asignan_personas(self):
        d = self._cont()
        d["resolucion"]["dominio_confirmado"] = False
        self.assertTrue(any("dominio confirmado" in e for e in vc.validar("contactos", d)))
        del d["resolucion"]["dominio_confirmado"]
        self.assertTrue(vc.validar("contactos", d))

    def test_correo_generico_no_es_contacto_de_decision(self):
        d = self._cont()
        d["contactos"][0].update({"correo": "clientes@empresa.com", "canal": ["correo"], "verificacion": "publico_en_sitio"})
        self.assertTrue(any("generico" in e for e in vc.validar("contactos", d)))

    def test_con_canal_va_antes_que_decisor_sin_canal(self):
        import contactos as ct
        d = self._cont()
        d["contactos"].insert(0, {"nombre": "Rector R", "cargo": "Rector", "tipo": "decisor", "fuente": "publica",
                                  "fuente_url": "https://e.com", "canal": [], "no_contactar": False})
        self.assertEqual(ct.mejor_candidato(d)["nombre"], "Ana Perez")

    def test_depuracion_de_cuentas_no_aprobadas(self):
        import contactos as ct
        lista = self._lista({"estado": "con_contacto", "canales": ["correo"], "contactos_ref": "contactos-c-x.json"})
        self.assertEqual(ct.archivos_a_depurar(lista, set()), ["contactos-c-x.json"])
        self.assertEqual(ct.archivos_a_depurar(lista, {"c-x"}), [])

    def test_aviso_lleva_el_contacto_solo_en_el_mensaje_enviado(self):
        import contactos as ct
        a = avisos.crear_aviso("lista-lunes", DEST_V, hoy=date(2026, 12, 14), cuenta_id="c-x",
                               contacto_texto=ct.texto_aviso(self._cont()))
        self.assertNotIn("Ana Perez", a["mensaje"])
        self.assertIn("Ana Perez", a["_mensaje_envio"])
        self.assertNotIn("_mensaje_envio", avisos.aviso_para_subir(a))
        self.assertEqual(vc.validar("aviso-ventas", avisos.aviso_para_subir(a)), [])

    def test_aviso_rechaza_telefono(self):
        with self.assertRaises(ValueError):
            avisos.crear_aviso("lista-lunes", DEST_V, resumen="Llamar al 300 123 4567")

    def test_contacto_pendiente_esta_en_el_catalogo(self):
        p = avisos.punto("contacto-pendiente")
        self.assertEqual(p["skill"], "resolucion-de-contacto")
        self.assertEqual(p["al_vencer"], "observacion")


if __name__ == "__main__":
    unittest.main(verbosity=2)
