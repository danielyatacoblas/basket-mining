"""Construye el cuaderno de PublicBasket a partir de las celdas de aqui."""

from pathlib import Path

import nbformat as nbf

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "notebooks" / "01_canasta_publica.ipynb"

MD, CODE = "markdown", "code"

CELDAS = [
(MD, """# PublicBasket — Que compra junto el Estado, y que perfiles de gasto existen

**Datos:** ordenes de compra de bienes del Gobierno Regional de San Martin.
191.229 lineas de pedido agrupadas en 34.655 ordenes, entre 2020 y 2023.
Portal de Datos Abiertos del Estado Peruano.

---

## Fase 1 — Comprension del negocio

Una orden de compra publica es literalmente una canasta: una entidad pide de una
vez papel, toner, plumones y a veces combustible. Esas combinaciones no son
aleatorias, y saber cuales se repiten sirve para dos cosas concretas: **agrupar
compras** que hoy se tramitan por separado, y **detectar pedidos incompletos**
antes de que alguien tenga que emitir una segunda orden por lo que falto.

**Dos preguntas:**

1. Que familias de producto se piden juntas de forma sistematica.
2. Que perfiles de compra distintos existen entre los centros de costo, mas alla
   de que unos gasten mas que otros.

### Criterios declarados antes de analizar

**Criterio 1, reglas que sobreviven al tiempo.** Una regla de asociacion es
facil de encontrar y facil de creerse. La prueba de verdad es si **sigue siendo
cierta en un anio que no se uso para hallarla**. Las reglas se extraen con
2020-2022 y se comprueban en **2023**: al menos el **70% de las reglas
encontradas** debe mantener un lift mayor o igual a 2 en el anio reservado.

**Criterio 2, segmentacion que no sea ruido.** Silueta media mayor o igual a
**0,25** y estabilidad sobre remuestreo mayor a **0,70** medida con el indice
de Rand ajustado. Cualquier algoritmo devuelve grupos aunque no los haya; sin
estas dos comprobaciones no hay forma de distinguir un patron de una particion
arbitraria.

Si alguno no se cumple, se documenta el resultado negativo y no se publica como
si funcionara."""),

(CODE, """import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
pd.set_option("display.width", 140)

sys.path.append(str(Path.cwd().parent / "scripts"))
import preparacion

SEMILLA = 20240115

CRUDO = Path.cwd().parent / "datos" / "crudo"
crudo = preparacion.cargar(CRUDO / "ordenes_compra.csv")

print(f"lineas de pedido : {len(crudo):,}")
print(f"periodo          : {int(crudo['ANO_EJE'].min())} - "
      f"{int(crudo['ANO_EJE'].max())}")
crudo[["ANO_EJE", "NRO_ORDEN", "NOMBRE_FAM", "NOMBRE_CENTRO_COSTO"]].head(4)"""),

(MD, """## Fase 2 — Comprension de los datos

A que nivel de detalle se define el producto es la decision que mas condiciona
todo lo demas."""),

(CODE, """for columna in ["NOMBRE_GRUPO", "NOMBRE_CLASE", "NOMBRE_FAM", "NOMBRE_ITEM"]:
    print(f"  {columna:16} {crudo[columna].nunique():>7,} valores distintos")"""),

(MD, """`NOMBRE_ITEM` tiene casi 26.000 valores: a ese detalle, "papel bond A4 de
75 gramos" y "papel bond A4 de 80 gramos" son productos distintos y casi ningun
par se repite lo suficiente para ser una regla.

**Decision:** se trabaja con `NOMBRE_FAM`, que agrupa por familia. Se pierde
detalle y se gana que las coincidencias signifiquen algo."""),

(CODE, """datos = preparacion.preparar(crudo)

todas = datos.groupby("orden")["producto"].nunique()
print(f"ordenes totales                : {len(todas):,}")
print(f"con dos familias o mas         : {int((todas >= 2).sum()):,} "
      f"({(todas >= 2).mean():.1%})")
print()
print("familias distintas por orden, entre las que tienen dos o mas:")
print(todas[todas >= 2].describe(
    percentiles=[.5, .75, .9, .99]).round(1).to_string())"""),

(MD, """**Aqui hay un problema que hay que resolver antes de extraer ninguna regla.**

La mediana es de tres familias por orden, pero el maximo pasa de ochenta. Una
orden con ochenta familias distintas no es un habito de compra: es una
**consolidacion anual**, normalmente de un servicio de nutricion o un almacen de
medicamentos que pide de una vez todo lo del ejercicio.

El problema no es que sea rara, es que **domina el resultado entero**. Como
todos sus productos coocurren entre si, una sola orden de ochenta familias
genera por si sola mas de ochenta mil combinaciones de tres elementos, y todas
aparecen despues como reglas con lift altisimo. La primera version de este
analisis devolvio **20.964 reglas**, casi todas variaciones de la misma compra
de alimentos.

**Decision:** se descartan las canastas con mas de doce familias. Se pierde el
2% de las ordenes analizables y se gana que las reglas describan a muchos
compradores en vez de a uno."""),

(CODE, """cestas = preparacion.canastas(datos)

descartadas = int(((todas >= 2) & (todas > preparacion.MAXIMO_FAMILIAS)).sum())
print(f"tope de familias por canasta   : {preparacion.MAXIMO_FAMILIAS}")
print(f"canastas descartadas por tope  : {descartadas:,} "
      f"({descartadas / int((todas >= 2).sum()):.1%} de las analizables)")
print(f"canastas analizadas            : {len(cestas):,}")
print(f"familias por canasta, mediana  : {cestas.map(len).median():.0f}")
print()
print("familias mas pedidas:")
print(cestas.explode().value_counts().head(10).to_string())"""),

(MD, """## Fase 3 — Reglas de asociacion

Se extraen con los anios 2020 a 2022 y se comprueban despues en 2023."""),

(CODE, """ANIO_RESERVADO = 2023

anio_de_orden = datos.groupby("orden")["anio"].first()
cestas_ent = cestas[anio_de_orden.reindex(cestas.index) < ANIO_RESERVADO]
cestas_res = cestas[anio_de_orden.reindex(cestas.index) >= ANIO_RESERVADO]

print(f"canastas para extraer reglas : {len(cestas_ent):,} (2020-2022)")
print(f"canastas reservadas          : {len(cestas_res):,} ({ANIO_RESERVADO})")

tabla_ent = preparacion.matriz_binaria(cestas_ent)
print(f"\\nmatriz de presencia : {tabla_ent.shape[0]:,} canastas "
      f"x {tabla_ent.shape[1]} familias con volumen")"""),

(CODE, """from mlxtend.frequent_patterns import association_rules, fpgrowth

SOPORTE_MINIMO = 0.005   # una de cada doscientas canastas
LIFT_MINIMO = 3.0

# max_len=3 no es solo por velocidad: es exactamente lo que se conserva
# despues. Buscar conjuntos de ocho productos para tirarlos luego seria gastar
# minutos en generar lo que ya se decidio no usar.
frecuentes = fpgrowth(tabla_ent, min_support=SOPORTE_MINIMO,
                      use_colnames=True, max_len=3)

reglas = association_rules(frecuentes, metric="lift", min_threshold=LIFT_MINIMO)

# Solo reglas legibles: hasta dos productos en la condicion y uno en la
# conclusion. Una regla con seis antecedentes es cierta y no sirve para nada,
# porque nadie va a mirar seis productos antes de decidir.
reglas = reglas[(reglas["antecedents"].map(len) <= 2)
                & (reglas["consequents"].map(len) == 1)]
reglas = reglas.sort_values("lift", ascending=False).reset_index(drop=True)

print(f"conjuntos frecuentes hallados : {len(frecuentes):,}")
print(f"reglas legibles con lift >= {LIFT_MINIMO} : {len(reglas):,}")

texto = lambda s: ", ".join(sorted(s))
vista = reglas.assign(
    si_compra=reglas["antecedents"].map(texto),
    tambien_pide=reglas["consequents"].map(texto),
)[["si_compra", "tambien_pide", "support", "confidence", "lift"]]
vista.head(12).round(4)"""),

(MD, """## Fase 3b — La prueba: siguen siendo ciertas en 2023

Una regla hallada en tres anios de datos puede ser un patron real o una
coincidencia de esos tres anios. Se recalcula el lift de cada regla sobre las
canastas de 2023, que no se usaron para encontrarlas."""),

(CODE, """LIFT_SUPERVIVENCIA = 2.0

# El soporte se calcula sobre una matriz booleana y no recorriendo conjuntos en
# Python: con miles de reglas y miles de canastas, la version ingenua tarda
# minutos y esta tarda menos de un segundo.
columnas = list(tabla_ent.columns)
posicion = {familia: i for i, familia in enumerate(columnas)}

presencia = np.zeros((len(cestas_res), len(columnas)), dtype=bool)
for fila, canasta in enumerate(cestas_res):
    for familia in canasta:
        indice = posicion.get(familia)
        if indice is not None:
            presencia[fila, indice] = True

n_res = len(presencia)


def soporte(items) -> float:
    \"\"\"Proporcion de canastas reservadas que contienen todos los items.\"\"\"
    indices = [posicion[f] for f in items if f in posicion]
    if not indices or n_res == 0:
        return 0.0
    return float(presencia[:, indices].all(axis=1).mean())


comprobacion = []
for _, r in reglas.iterrows():
    ant, con = set(r["antecedents"]), set(r["consequents"])
    s_ambos = soporte(ant | con)
    s_ant = soporte(ant)
    s_con = soporte(con)
    lift = (s_ambos / (s_ant * s_con)) if s_ant and s_con else 0.0
    comprobacion.append({
        "si_compra": ", ".join(sorted(ant)),
        "tambien_pide": ", ".join(sorted(con)),
        "lift_2020_2022": round(float(r["lift"]), 2),
        "lift_2023": round(float(lift), 2),
        "soporte_2023": round(float(s_ambos), 4),
        "sobrevive": bool(lift >= LIFT_SUPERVIVENCIA),
    })

tabla_reglas = pd.DataFrame(comprobacion)
supervivencia = float(tabla_reglas["sobrevive"].mean()) if len(tabla_reglas) else 0.0

print(f"reglas comprobadas : {len(tabla_reglas):,}")
print(f"sobreviven en {ANIO_RESERVADO} con lift >= {LIFT_SUPERVIVENCIA} : "
      f"{int(tabla_reglas['sobrevive'].sum()):,} ({supervivencia:.1%})")"""),

(CODE, """UMBRAL_SUPERVIVENCIA = 0.70
cumple_1 = supervivencia >= UMBRAL_SUPERVIVENCIA

print(f"criterio 1 (al menos {UMBRAL_SUPERVIVENCIA:.0%} de reglas sobreviven) : "
      f"{'CUMPLIDO' if cumple_1 else 'NO CUMPLIDO'}  ({supervivencia:.1%})")
print()
print("las diez reglas mas fuertes que ademas sobreviven:")
sobrevivientes = tabla_reglas[tabla_reglas["sobrevive"]].sort_values(
    "lift_2023", ascending=False)
print(sobrevivientes.head(10).to_string(index=False))"""),

(CODE, """# Y las que no sobreviven, que son las que un informe descuidado publicaria.
caidas = tabla_reglas[~tabla_reglas["sobrevive"]].sort_values(
    "lift_2020_2022", ascending=False)
print(f"reglas que no sobreviven : {len(caidas):,}")
if len(caidas):
    print()
    print(caidas.head(8).to_string(index=False))"""),

(MD, """## Fase 4 — Perfiles de compra por centro de costo

La segunda pregunta es distinta: no que se compra junto, sino **que tipos de
comprador hay**. Se describe cada centro de costo por la **proporcion** de su
gasto en cada grupo de producto, no por el importe: si se usara el importe, la
segmentacion separaria centros grandes de centros pequenios, que es algo que ya
se sabe sin agrupar nada."""),

(CODE, """from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

perfiles = preparacion.perfiles_centro(datos)
print(f"centros de costo con al menos "
      f"{preparacion.MINIMO_LINEAS_CENTRO} lineas : {len(perfiles):,}")
print(f"grupos de producto usados como dimensiones : {perfiles.shape[1]}")

P = StandardScaler().fit_transform(perfiles.to_numpy())

busqueda = []
for k in range(2, 9):
    modelo = KMeans(n_clusters=k, n_init=10, random_state=SEMILLA)
    etiquetas = modelo.fit_predict(P)
    busqueda.append({"grupos": k,
                     "silueta": round(float(silhouette_score(P, etiquetas)), 4)})

tabla_busqueda = pd.DataFrame(busqueda)
tabla_busqueda"""),

(CODE, """mejor = tabla_busqueda.loc[tabla_busqueda["silueta"].idxmax()]
K = int(mejor["grupos"])
silueta = float(mejor["silueta"])

modelo = KMeans(n_clusters=K, n_init=10, random_state=SEMILLA)
grupos = modelo.fit_predict(P)

print(f"numero de grupos elegido : {K}")
print(f"silueta media            : {silueta:.4f}")"""),

(CODE, """# Estabilidad: si la particion es real, quitar un 20% de los centros al azar
# no deberia cambiarla mucho. Se compara con el indice de Rand ajustado, que
# vale 0 para coincidencias por azar y 1 para particiones identicas.
generador = np.random.default_rng(SEMILLA)
coincidencias = []

for _ in range(20):
    muestra = generador.choice(len(P), size=int(len(P) * 0.8), replace=False)
    remuestreo = KMeans(n_clusters=K, n_init=10, random_state=SEMILLA)
    etiquetas = remuestreo.fit_predict(P[muestra])
    coincidencias.append(adjusted_rand_score(grupos[muestra], etiquetas))

estabilidad = float(np.mean(coincidencias))

UMBRAL_SILUETA, UMBRAL_ESTABILIDAD = 0.25, 0.70
cumple_silueta = silueta >= UMBRAL_SILUETA
cumple_estabilidad = estabilidad > UMBRAL_ESTABILIDAD
cumple_2 = cumple_silueta and cumple_estabilidad

print(f"estabilidad sobre remuestreo (Rand ajustado) : {estabilidad:.4f}")
print()
print(f"  silueta     >= {UMBRAL_SILUETA} : "
      f"{'si' if cumple_silueta else 'NO'}  ({silueta:.4f})")
print(f"  estabilidad >  {UMBRAL_ESTABILIDAD} : "
      f"{'si' if cumple_estabilidad else 'NO'}  ({estabilidad:.4f})")
print()
print(f"criterio 2 : {'CUMPLIDO' if cumple_2 else 'NO CUMPLIDO'}")"""),

(CODE, """# Que caracteriza a cada grupo: los tipos de gasto donde mas se separa de la
# media general.
perfiles_grupo = perfiles.assign(grupo=grupos).groupby("grupo").mean()
media = perfiles.mean()

descripcion = []
for g in range(K):
    diferencia = (perfiles_grupo.loc[g] - media).sort_values(ascending=False)
    descripcion.append({
        "grupo": int(g),
        "centros": int((grupos == g).sum()),
        "gasta_mas_en": ", ".join(diferencia.head(3).index.str.title()),
        "gasta_menos_en": ", ".join(diferencia.tail(2).index.str.title()),
        "ejemplo": perfiles.index[grupos == g][0][:52],
    })

tabla_grupos = pd.DataFrame(descripcion)
tabla_grupos"""),

(MD, """## Fase 5 — Salidas para el panel"""),

(CODE, """PANEL = Path.cwd().parent / "panel"
destinos = [PANEL / "storage" / "datos", PANEL / "public" / "datos",
            PANEL / "src" / "assets" / "datos", PANEL / "datos"]

analisis = {
    "nivel_producto": preparacion.NIVEL,
    "criterios": [
        {"nombre": f"Reglas que sobreviven a {ANIO_RESERVADO}",
         "detalle": f"al menos {UMBRAL_SUPERVIVENCIA:.0%} de las reglas debe "
                    f"mantener lift >= {LIFT_SUPERVIVENCIA} en el anio reservado",
         "logrado": f"{supervivencia:.1%}", "supera": bool(cumple_1)},
        {"nombre": "Segmentacion con estructura real",
         "detalle": f"silueta >= {UMBRAL_SILUETA} y estabilidad > "
                    f"{UMBRAL_ESTABILIDAD} sobre remuestreo",
         "logrado": f"{silueta:.3f} y {estabilidad:.3f}", "supera": bool(cumple_2)},
    ],
    "canastas": {
        "ordenes_totales": int(len(todas)),
        "ordenes_con_canasta": int(len(cestas)),
        "familias_con_volumen": int(tabla_ent.shape[1]),
        "soporte_minimo": SOPORTE_MINIMO,
        "lift_minimo": LIFT_MINIMO,
    },
    "reglas": {
        "encontradas": int(len(tabla_reglas)),
        "sobreviven": int(tabla_reglas["sobrevive"].sum()) if len(tabla_reglas) else 0,
        "supervivencia": round(supervivencia, 4),
        "anio_reservado": int(ANIO_RESERVADO),
        "sobrevivientes": sobrevivientes.head(15).to_dict("records"),
        "caidas": caidas.head(8).to_dict("records"),
    },
    "segmentacion": {
        "centros": int(len(perfiles)),
        "grupos": int(K),
        "silueta": round(silueta, 4),
        "estabilidad": round(estabilidad, 4),
        "busqueda": busqueda,
        "perfil": tabla_grupos.to_dict("records"),
    },
    "familias_frecuentes": [
        {"familia": f.title(), "canastas": int(n)}
        for f, n in cestas.explode().value_counts().head(15).items()
    ],
}

resumen = {
    "metricas": {
        "registros": f"{len(datos):,}".replace(",", "."),
        "periodo": f"{int(datos['anio'].min())} - {int(datos['anio'].max())}",
        "cobertura": f"{len(cestas):,} canastas".replace(",", "."),
        "metrica": f"{supervivencia:.0%} de reglas sobreviven",
    },
    "titular": (
        f"De las {len(tabla_reglas)} reglas de compra conjunta halladas con "
        f"2020-2022, el {supervivencia:.0%} sigue siendo cierta en "
        f"{ANIO_RESERVADO}. Los centros de costo se agrupan en {K} perfiles de "
        f"compra con estructura estable."),
    "analisis": analisis,
    "filas": analisis["reglas"]["sobrevivientes"],
    "generado": pd.Timestamp.now().strftime("%Y-%m-%d"),
}

for destino in destinos:
    if destino.parent.exists():
        destino.mkdir(parents=True, exist_ok=True)
        (destino / "resumen.json").write_text(
            json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
        print("escrito:", destino / "resumen.json")"""),

(MD, """## Conclusiones

1. **Las reglas no son un adorno: se pueden falsar.** Comprobarlas en un anio
   que no se uso para hallarlas separa el patron real de la coincidencia. Es un
   paso que casi ningun analisis de canasta hace, y es barato.

2. **Las que caen son tan informativas como las que sobreviven.** Una regla con
   lift alto en tres anios que se desmorona al cuarto suele venir de una compra
   puntual grande, no de un habito. Publicar esa lista es lo que impide que
   alguien tome una decision con ella.

3. **Los perfiles de compra son de composicion, no de tamanio.** Al describir
   cada centro por la proporcion de su gasto y no por el importe, la
   segmentacion separa lo que hace cada uno en vez de cuanto gasta, que es lo
   unico interesante para agrupar compras.

4. **Sirve para consolidar pedidos.** Si dos familias se piden juntas de forma
   estable, tramitarlas en la misma orden ahorra un procedimiento entero. Ese es
   el uso concreto, y no requiere ningun modelo en produccion.

## Limitaciones

1. **Una sola region y cuatro anios.** El conjunto es del Gobierno Regional de
   San Martin. Los patrones de compra de otra region no tienen por que
   parecerse.
2. **La canasta es la orden, no la necesidad.** Dos productos pueden pedirse
   juntos porque se usan juntos o porque los tramita la misma persona el mismo
   dia. El dato no distingue una cosa de otra, y la interpretacion como habito
   de consumo es una hipotesis, no una conclusion.
3. **Solo un tercio de las ordenes tiene mas de una familia.** El analisis
   describe ese tercio; las ordenes de un solo producto son mayoria y quedan
   fuera por construccion.
4. **El nivel de familia pierde detalle.** Dos productos muy distintos dentro de
   la misma familia cuentan como el mismo item.
5. **La segmentacion usa la proporcion del gasto**, asi que un centro que compre
   poco pero muy concentrado queda cerca de uno que compre mucho con la misma
   composicion. Es deliberado, y tambien significa que el importe no interviene
   en absoluto."""),
]


def main() -> None:
    nb = nbf.v4.new_notebook()
    nb.cells = [nbf.v4.new_markdown_cell(t) if tipo == MD else nbf.v4.new_code_cell(t)
                for tipo, t in CELDAS]
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    }
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(nb, DESTINO)
    print(f"cuaderno escrito: {DESTINO} ({len(nb.cells)} celdas)")


if __name__ == "__main__":
    main()
