"""Pruebas del contrato entre el cuaderno y el panel.

Las reglas que caen son tan informativas como las que aguantan: son exactamente
lo que un informe descuidado publicaria. El contrato exige que el panel reciba
las dos listas.
"""

import json
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
DESTINOS = [
    RAIZ / "panel" / "storage" / "datos" / "resumen.json",
    RAIZ / "panel" / "datos" / "resumen.json",
]


@pytest.fixture(scope="module")
def analisis():
    for ruta in DESTINOS:
        if ruta.exists():
            return json.loads(ruta.read_text(encoding="utf-8"))["analisis"]
    pytest.skip("ejecuta el cuaderno para generar resumen.json")


class TestCriterios:
    def test_son_dos_y_traen_veredicto(self, analisis):
        assert len(analisis["criterios"]) == 2
        for c in analisis["criterios"]:
            assert isinstance(c["supera"], bool)


class TestReglas:
    def test_llegan_las_dos_listas(self, analisis):
        r = analisis["reglas"]
        assert "sobrevivientes" in r and "caidas" in r

    def test_las_supervivientes_aguantan_el_anio_reservado(self, analisis):
        for regla in analisis["reglas"]["sobrevivientes"]:
            assert regla["sobrevive"] is True
            assert regla["lift_2023"] >= 2.0

    def test_las_caidas_no_aguantan(self, analisis):
        for regla in analisis["reglas"]["caidas"]:
            assert regla["sobrevive"] is False
            assert regla["lift_2023"] < 2.0

    def test_la_supervivencia_coincide_con_los_conteos(self, analisis):
        r = analisis["reglas"]
        assert r["supervivencia"] == pytest.approx(
            r["sobreviven"] / r["encontradas"], abs=0.001)

    def test_cada_regla_tiene_condicion_y_conclusion(self, analisis):
        for regla in (analisis["reglas"]["sobrevivientes"]
                      + analisis["reglas"]["caidas"]):
            assert regla["si_compra"] and regla["tambien_pide"]
            assert regla["si_compra"] != regla["tambien_pide"]

    def test_el_anio_reservado_es_posterior_al_de_extraccion(self, analisis):
        assert analisis["reglas"]["anio_reservado"] == 2023


class TestSegmentacion:
    def test_publica_silueta_y_estabilidad_juntas(self, analisis):
        # Cualquier algoritmo devuelve grupos aunque no los haya: publicar el
        # numero de grupos sin las dos cifras seria presentar una particion
        # arbitraria como un descubrimiento.
        s = analisis["segmentacion"]
        assert "silueta" in s and "estabilidad" in s
        assert 0.0 <= s["silueta"] <= 1.0
        assert -1.0 <= s["estabilidad"] <= 1.0

    def test_los_centros_del_perfil_suman_el_total(self, analisis):
        s = analisis["segmentacion"]
        assert sum(p["centros"] for p in s["perfil"]) == s["centros"]

    def test_hay_un_perfil_por_grupo(self, analisis):
        s = analisis["segmentacion"]
        assert len(s["perfil"]) == s["grupos"]

    def test_la_busqueda_probo_varios_valores(self, analisis):
        # Sin la busqueda no se puede saber si el numero elegido es el mejor.
        assert len(analisis["segmentacion"]["busqueda"]) >= 3

    def test_el_numero_elegido_es_el_de_mejor_silueta(self, analisis):
        s = analisis["segmentacion"]
        mejor = max(s["busqueda"], key=lambda b: b["silueta"])
        assert mejor["grupos"] == s["grupos"]


class TestCanastas:
    def test_el_tope_dejo_fuera_algunas_ordenes(self, analisis):
        c = analisis["canastas"]
        assert c["ordenes_con_canasta"] < c["ordenes_totales"]

    def test_los_umbrales_estan_publicados(self, analisis):
        c = analisis["canastas"]
        assert c["soporte_minimo"] > 0
        assert c["lift_minimo"] >= 1.0
