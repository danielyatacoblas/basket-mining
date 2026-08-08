"""Pruebas de la construccion de canastas y perfiles.

El tope de familias por canasta no es un detalle: sin el, una sola orden de
consolidacion anual genera decenas de miles de combinaciones que despues
aparecen como reglas. La primera corrida devolvio 20.964 reglas por eso.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import preparacion


def crudo_de_prueba(filas: list[dict]) -> pd.DataFrame:
    base = {"ANO_EJE": 2021, "SEC_EJEC": 924, "NRO_ORDEN": 1,
            "NOMBRE_FAM": "PAPELES BOND", "VALOR_CCOSTO": 100.0,
            "NOMBRE_CENTRO_COSTO": "ALMACEN", "NOMBRE_GRUPO": "UTILES"}
    return pd.DataFrame([{**base, **f} for f in filas])


class TestIdentificadorDeOrden:
    def test_el_numero_solo_no_identifica_la_orden(self):
        # El mismo numero se repite entre entidades y entre anios.
        d = preparacion.preparar(crudo_de_prueba([
            {"NRO_ORDEN": 1, "SEC_EJEC": 924},
            {"NRO_ORDEN": 1, "SEC_EJEC": 925},
            {"NRO_ORDEN": 1, "SEC_EJEC": 924, "ANO_EJE": 2022},
        ]))
        assert d["orden"].nunique() == 3


class TestCanastas:
    def test_descarta_las_ordenes_de_un_solo_producto(self):
        # No pueden generar ninguna regla y hundirian el soporte de las demas.
        d = preparacion.preparar(crudo_de_prueba([
            {"NRO_ORDEN": 1, "NOMBRE_FAM": "PAPELES BOND"},
            {"NRO_ORDEN": 2, "NOMBRE_FAM": "PAPELES BOND"},
            {"NRO_ORDEN": 2, "NOMBRE_FAM": "TONERS"},
        ]))
        cestas = preparacion.canastas(d)
        assert len(cestas) == 1
        assert set(cestas.iloc[0]) == {"PAPELES BOND", "TONERS"}

    def test_las_repeticiones_del_mismo_producto_cuentan_una_vez(self):
        d = preparacion.preparar(crudo_de_prueba([
            {"NOMBRE_FAM": "PAPELES BOND"},
            {"NOMBRE_FAM": "PAPELES BOND"},
            {"NOMBRE_FAM": "TONERS"},
        ]))
        cestas = preparacion.canastas(d)
        assert len(cestas.iloc[0]) == 2

    def test_descarta_las_ordenes_de_consolidacion_anual(self):
        # Una orden con muchas familias domina el resultado entero: todos sus
        # productos coocurren entre si.
        muchas = [{"NOMBRE_FAM": f"FAMILIA {i}"}
                  for i in range(preparacion.MAXIMO_FAMILIAS + 5)]
        normal = [{"NRO_ORDEN": 2, "NOMBRE_FAM": "PAPELES BOND"},
                  {"NRO_ORDEN": 2, "NOMBRE_FAM": "TONERS"}]
        cestas = preparacion.canastas(preparacion.preparar(
            crudo_de_prueba(muchas + normal)))
        assert len(cestas) == 1, "la orden gigante debia quedar fuera"

    def test_una_orden_justo_en_el_tope_se_conserva(self):
        justas = [{"NOMBRE_FAM": f"FAMILIA {i}"}
                  for i in range(preparacion.MAXIMO_FAMILIAS)]
        cestas = preparacion.canastas(preparacion.preparar(
            crudo_de_prueba(justas)))
        assert len(cestas) == 1

    def test_el_tope_es_explicito(self):
        assert preparacion.MAXIMO_FAMILIAS == 12


class TestMatrizBinaria:
    def test_filtra_los_productos_sin_volumen(self):
        # Un producto que aparece cinco veces genera reglas de lift altisimo
        # por puro azar.
        comunes = [{"NRO_ORDEN": i, "NOMBRE_FAM": p}
                   for i in range(60) for p in ("PAPELES BOND", "TONERS")]
        raro = [{"NRO_ORDEN": 0, "NOMBRE_FAM": "PRODUCTO RARO"}]
        cestas = preparacion.canastas(preparacion.preparar(
            crudo_de_prueba(comunes + raro)))

        tabla = preparacion.matriz_binaria(cestas, minimo_apariciones=30)
        assert "PRODUCTO RARO" not in tabla.columns
        assert set(tabla.columns) == {"PAPELES BOND", "TONERS"}

    def test_solo_deja_canastas_con_dos_productos_tras_el_filtro(self):
        filas = ([{"NRO_ORDEN": i, "NOMBRE_FAM": p}
                  for i in range(60) for p in ("PAPELES BOND", "TONERS")]
                 + [{"NRO_ORDEN": 999, "NOMBRE_FAM": "PAPELES BOND"},
                    {"NRO_ORDEN": 999, "NOMBRE_FAM": "OTRO RARO"}])
        cestas = preparacion.canastas(preparacion.preparar(crudo_de_prueba(filas)))
        tabla = preparacion.matriz_binaria(cestas, minimo_apariciones=30)
        # La 999 se queda con un solo producto tras el filtro y sale.
        assert (tabla.sum(axis=1) >= 2).all()

    def test_la_tabla_es_booleana(self):
        filas = [{"NRO_ORDEN": i, "NOMBRE_FAM": p}
                 for i in range(40) for p in ("A", "B")]
        cestas = preparacion.canastas(preparacion.preparar(crudo_de_prueba(filas)))
        tabla = preparacion.matriz_binaria(cestas, minimo_apariciones=10)
        assert tabla.dtypes.eq(bool).all()


class TestPerfiles:
    def test_usa_proporcion_y_no_importe(self):
        # Con el importe, la segmentacion separaria centros grandes de
        # pequenios, que es algo que ya se sabe sin agrupar nada.
        grande = [{"NOMBRE_CENTRO_COSTO": "GRANDE", "NOMBRE_GRUPO": "UTILES",
                   "VALOR_CCOSTO": 1000.0, "NRO_ORDEN": i} for i in range(150)]
        pequeno = [{"NOMBRE_CENTRO_COSTO": "PEQUENO", "NOMBRE_GRUPO": "UTILES",
                    "VALOR_CCOSTO": 1.0, "NRO_ORDEN": i} for i in range(150)]
        perfiles = preparacion.perfiles_centro(
            preparacion.preparar(crudo_de_prueba(grande + pequeno)))

        # Ambos gastan el 100% en el mismo grupo: deben quedar identicos.
        assert perfiles.loc["GRANDE"].equals(perfiles.loc["PEQUENO"])

    def test_cada_perfil_suma_uno(self):
        filas = [{"NOMBRE_CENTRO_COSTO": "A", "NOMBRE_GRUPO": g,
                  "VALOR_CCOSTO": v, "NRO_ORDEN": i}
                 for i, (g, v) in enumerate(
                     [("UTILES", 30.0), ("COMBUSTIBLE", 70.0)] * 60)]
        perfiles = preparacion.perfiles_centro(
            preparacion.preparar(crudo_de_prueba(filas)))
        assert perfiles.sum(axis=1).iloc[0] == pytest.approx(1.0)

    def test_descarta_los_centros_sin_volumen(self):
        # Un centro con pocas lineas no tiene un perfil, tiene anecdotas.
        grande = [{"NOMBRE_CENTRO_COSTO": "GRANDE", "NRO_ORDEN": i}
                  for i in range(preparacion.MINIMO_LINEAS_CENTRO + 10)]
        chico = [{"NOMBRE_CENTRO_COSTO": "CHICO", "NRO_ORDEN": 900}]
        perfiles = preparacion.perfiles_centro(
            preparacion.preparar(crudo_de_prueba(grande + chico)))
        assert "CHICO" not in perfiles.index
        assert "GRANDE" in perfiles.index
