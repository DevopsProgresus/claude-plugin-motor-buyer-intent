import json, os, sys, tempfile, unittest
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import espacio, puntaje, valida_contrato as vc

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

    def test_plan_hubspot_creado_sin_fuente_falla(self):
        d = {"cliente": "acme", "generado": "2026-12-14T09:00:00", "campana": {"nombre": "BI"},
             "objetos": [{"tipo": "campana", "nombre": "BI", "estado": "creado", "via": "herramienta_hubspot", "aprobado_por": "Cristian"}]}
        self.assertTrue(any("documentacion oficial" in e for e in vc.validar("plan-hubspot", d)))

    def test_campo_faltante(self):
        self.assertTrue(vc.validar("informe-ciclo", {"cliente": "acme"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
