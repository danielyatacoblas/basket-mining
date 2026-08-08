"""Construccion de las canastas y de los perfiles de compra.

Una canasta es una orden de compra: todo lo que una entidad pidio de una vez.
Las ordenes de un solo producto se descartan porque no pueden aportar ninguna
regla, y dejarlas solo hundiria el soporte de todas las demas.
"""

import pandas as pd

# Nivel de agregacion del producto. NOMBRE_ITEM tiene 25.804 valores: a ese
# detalle casi ningun par se repite lo bastante para ser una regla. NOMBRE_FAM
# agrupa por familia (papeles bond, toners) y es donde hay senial.
NIVEL = "NOMBRE_FAM"

# Un centro de costo con pocas lineas no tiene un perfil de compra, tiene
# anecdotas.
MINIMO_LINEAS_CENTRO = 100


def cargar(ruta) -> pd.DataFrame:
    return pd.read_csv(ruta, sep=";", encoding="utf-8-sig", low_memory=False)


def preparar(crudo: pd.DataFrame) -> pd.DataFrame:
    datos = crudo.copy()

    # Una orden se identifica por anio, ejecutora y numero: el numero solo se
    # repite entre entidades y entre anios.
    datos["orden"] = (datos["ANO_EJE"].astype(str) + "-"
                      + datos["SEC_EJEC"].astype(str) + "-"
                      + datos["NRO_ORDEN"].astype(str))

    datos["producto"] = datos[NIVEL].astype(str).str.strip().str.upper()
    datos["anio"] = pd.to_numeric(datos["ANO_EJE"], errors="coerce")
    datos["valor"] = pd.to_numeric(datos["VALOR_CCOSTO"], errors="coerce")
    datos["centro"] = datos["NOMBRE_CENTRO_COSTO"].astype(str).str.strip()
    datos["grupo"] = datos["NOMBRE_GRUPO"].astype(str).str.strip()

    return datos[datos["producto"].ne("NAN") & datos["anio"].notna()]


# Tope de familias por canasta. Una orden con ochenta familias distintas no es
# un habito de compra: es una consolidacion anual. Y como todos sus productos
# coocurren entre si, genera por si sola decenas de miles de combinaciones que
# despues aparecen como reglas con lift altisimo.
MAXIMO_FAMILIAS = 12


def canastas(datos: pd.DataFrame) -> pd.Series:
    """Una fila por orden con el conjunto de familias distintas que contiene.

    Se descartan dos extremos:

    - Las ordenes de una sola familia, que no pueden generar ninguna regla y,
      contadas en el denominador, hunden el soporte de todas las demas.
    - Las ordenes con mas de MAXIMO_FAMILIAS familias, por el motivo explicado
      arriba: una sola de ellas domina el resultado entero.
    """
    por_orden = datos.groupby("orden")["producto"].apply(
        lambda s: sorted(set(s)))
    tamano = por_orden.map(len)
    return por_orden[(tamano >= 2) & (tamano <= MAXIMO_FAMILIAS)]


def matriz_binaria(cestas: pd.Series, minimo_apariciones: int = 30):
    """Tabla de presencia por canasta, limitada a los productos con volumen.

    Un producto que aparece cinco veces puede generar una regla de soporte
    ridiculo y lift altisimo por puro azar. El filtro es la primera defensa
    contra ese tipo de hallazgo.
    """
    explotado = cestas.explode()
    frecuentes = explotado.value_counts()
    frecuentes = frecuentes[frecuentes >= minimo_apariciones].index

    filtrado = explotado[explotado.isin(frecuentes)]
    tabla = pd.crosstab(filtrado.index, filtrado.values).astype(bool)
    # Tras el filtro puede quedar alguna canasta con un solo producto.
    return tabla[tabla.sum(axis=1) >= 2]


def perfiles_centro(datos: pd.DataFrame) -> pd.DataFrame:
    """Composicion del gasto de cada centro de costo, en proporcion.

    Se usa la proporcion y no el importe porque, si no, la segmentacion
    separaria centros grandes de centros pequenios, que es algo que ya se sabe
    sin agrupar nada.
    """
    lineas = datos.groupby("centro").size()
    grandes = lineas[lineas >= MINIMO_LINEAS_CENTRO].index

    gasto = (datos[datos["centro"].isin(grandes)]
             .pivot_table(index="centro", columns="grupo", values="valor",
                          aggfunc="sum", fill_value=0.0))
    total = gasto.sum(axis=1).replace(0, 1.0)
    return gasto.div(total, axis=0)
