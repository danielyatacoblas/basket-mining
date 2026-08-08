# PublicBasket — Que compra junto el Estado, y que perfiles de gasto existen

Una orden de compra publica es literalmente una canasta: una entidad pide de una
vez papel, toner, plumones y a veces combustible. Este proyecto extrae las
combinaciones que se repiten y **comprueba si siguen siendo ciertas en un anio
que no se uso para hallarlas**.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/mlxtend-FP--Growth-1f72b8" alt="mlxtend">
  <img src="https://img.shields.io/badge/Interfaz-Laravel%2013-ff2d20?logo=laravel&logoColor=white" alt="Laravel">
  <img src="https://img.shields.io/badge/Canastas-11.179-1f72b8" alt="Canastas">
  <img src="https://img.shields.io/badge/Licencia-Propietaria-red" alt="Licencia">
</p>

![Panel de PublicBasket](docs/screenshots/panel.png)

## Que responde

Las combinaciones de una orden de compra no son aleatorias, y saber cuales se
repiten sirve para dos cosas concretas: **agrupar compras** que hoy se tramitan
por separado, y **detectar pedidos incompletos** antes de que alguien tenga que
emitir una segunda orden por lo que falto.

Dos preguntas:

1. Que familias de producto se piden juntas de forma sistematica.
2. Que perfiles de compra existen entre los centros de costo, mas alla de que
   unos gasten mas que otros.

## Los criterios, declarados antes de analizar

**Una regla de asociacion es facil de encontrar y facil de creerse.** Con
suficiente busqueda siempre aparece alguna combinacion con lift alto. La prueba
de verdad es si sigue siendo cierta en datos que no se usaron para hallarla, y
eso casi ningun analisis de canasta lo hace.

| Criterio | Umbral | Logrado | |
|---|---|---|:--:|
| Reglas que sobreviven al anio reservado | ≥ 70% mantiene lift ≥ 2 en 2023 | **98,9%** | cumplido |
| Segmentacion con estructura real | silueta ≥ 0,25 y estabilidad > 0,70 | **0,443 y 0,748** | cumplido |

La segunda existe porque **cualquier algoritmo de agrupamiento devuelve grupos
aunque no los haya**. La silueta dice si estan separados; la estabilidad, si
vuelven a salir los mismos al quitar un 20% de los centros al azar, medida con
el indice de Rand ajustado.

## El problema que hubo que resolver primero

**La primera version devolvio 20.964 reglas**, casi todas variaciones de la
misma compra de alimentos.

La mediana es de tres familias por orden, pero el maximo pasa de ochenta. Una
orden con ochenta familias no es un habito de compra: es una **consolidacion
anual**, normalmente de un servicio de nutricion que pide de una vez todo lo del
ejercicio. Y como todos sus productos coocurren entre si, **una sola orden
genera mas de ochenta mil combinaciones de tres elementos**, todas con lift
altisimo.

Con un tope de doce familias por canasta se pierde el 2% de las ordenes
analizables y las reglas bajan a **1.305**, que describen a muchos compradores
en vez de a uno.

## Como se construye la canasta

| | |
|---|---|
| Ordenes de compra totales | 34.655 |
| Con dos familias o mas | 12.324 (35,6%) |
| Analizadas, tras el tope de 12 familias | 11.179 |
| Nivel de producto | `NOMBRE_FAM`, familia |
| Familias con volumen suficiente | 272 |
| Soporte minimo | 0,5% de las canastas |
| Reglas extraidas con | 2020, 2021 y 2022 |
| Reglas comprobadas en | 2023 |

## Que se compra junto

Las reglas mas fuertes que ademas sobreviven:

| Si compra | Tambien pide | Lift 2020-2022 | Lift 2023 |
|---|---|---:|---:|
| Carnes de bovinos, embutidos | Carnes de porcinos | 158,0 | 224,0 |
| **Tuercas de acero** | **Pernos de acero** | 105,9 | 218,4 |
| Aceites lubricantes, soluciones para limpiar | Aditivos en general | 52,4 | 212,3 |
| Ambientadores, filtros de aire | Aditivos en general | 48,4 | 208,0 |

Que tuercas y pernos aparezcan con lift 218 no descubre nada, y por eso mismo es
buena senial: si el metodo no encontrara **eso**, no habria que creerle lo
demas.

## Y las que no sobreviven

| Si compra | Tambien pide | Lift 2020-2022 | Lift 2023 |
|---|---|---:|---:|
| Guantes para examen, mascarillas | Ropa quirurgica para personal | 22,6 | **0,0** |
| Guantes para examen descartables | Guantes quirurgicos descartables | 20,7 | **0,0** |
| Filtros de petroleo, soluciones para limpiar | Aditivos en general | 52,2 | **0,0** |

Las dos primeras son el **patron de compra de la pandemia**: guantes,
mascarillas y ropa quirurgica pedidos juntos entre 2020 y 2022, y desaparecido
en 2023. Es una regla real de su momento y una recomendacion equivocada para
hoy. Exactamente lo que un informe sin validacion temporal habria publicado como
hallazgo.

## Los perfiles de compra

Los 285 centros de costo con volumen suficiente se separan en **dos grupos**, y
solo dos: con tres o mas la silueta cae de 0,44 a 0,20.

| Grupo | Centros | Gasta mas en |
|---|---:|---|
| 0 | 258 | Equipos y suministros medicos, hospitalizacion, instrumental |
| 1 | 27 | Construccion, repuestos de transporte terrestre, combustibles |

No es un descubrimiento sofisticado —salud frente a infraestructura— pero es
**estable**, y eso es lo que se declaro que habia que demostrar.

**Por que familia y no producto.** `NOMBRE_ITEM` tiene casi 26.000 valores: a
ese detalle, "papel bond A4 de 75 gramos" y "de 80 gramos" son productos
distintos y casi ningun par se repite lo suficiente para ser una regla. Con
familia se pierde detalle y se gana que las coincidencias signifiquen algo.

**Por que se descartan las ordenes de un solo producto.** No pueden generar
ninguna regla y, contadas en el denominador, hundirian el soporte de todas las
demas hasta hacerlo ilegible.

**Por que solo reglas de hasta dos condiciones.** Una regla con seis
antecedentes puede ser cierta y no sirve para nada: nadie va a mirar seis
productos antes de decidir.

## Perfiles de compra

Cada centro de costo se describe por la **proporcion** de su gasto en cada grupo
de producto, no por el importe. Con el importe, la segmentacion separaria
centros grandes de centros pequenios, que es algo que ya se sabe sin agrupar
nada.

Solo entran los centros con al menos 100 lineas de pedido: uno con menos no
tiene un perfil de compra, tiene anecdotas.

## Limitaciones

Estan desarrolladas en el cuaderno. Las tres que mas condicionan la lectura:

- **La canasta es la orden, no la necesidad.** Dos productos pueden pedirse
  juntos porque se usan juntos o porque los tramita la misma persona el mismo
  dia. El dato no distingue una cosa de otra, y leerlo como habito de consumo es
  una hipotesis, no una conclusion.
- **Solo un tercio de las ordenes tiene mas de una familia.** El analisis
  describe ese tercio; las ordenes de un solo producto son mayoria y quedan
  fuera por construccion.
- **Una sola region y cuatro anios.** Los patrones de compra de otra region no
  tienen por que parecerse.

## Datos

| | |
|---|---|
| Fuente | Ordenes de compra de bienes del Gobierno Regional de San Martin |
| Publicacion | Portal de Datos Abiertos del Estado Peruano |
| Volumen | 191.229 lineas de pedido en 34.655 ordenes |
| Cobertura | 2020 a 2023, 18 entidades ejecutoras, 1.516 centros de costo |
| Niveles de producto | 71 grupos, 383 clases, 2.655 familias, 25.804 items |

## Estructura

```
public-basket-mining/
├── datos/crudo/                    descargado por script, no versionado
├── scripts/
│   ├── descargar_datos.py          descarga reproducible
│   ├── preparacion.py              canastas y perfiles de compra
│   └── generar_cuaderno.py         construye el cuaderno desde codigo
├── notebooks/
│   └── 01_canasta_publica.ipynb    analisis ejecutado
├── panel/                          interfaz en Laravel 13 y Blade
└── docs/                           contrato de datos y capturas
```

## Como reproducirlo

```bash
python scripts/descargar_datos.py
jupyter notebook notebooks/01_canasta_publica.ipynb
```

El cuaderno escribe `panel/storage/datos/resumen.json`. El panel **no calcula
nada**: lee ese archivo y dibuja.

```bash
cd panel
composer install
php artisan serve      # http://localhost:8000
```

Detalle del contrato entre ambos en [docs/CONEXION.md](docs/CONEXION.md).

## Pruebas

```bash
pytest tests                 # logica de preparacion y contrato del panel
cd panel && npm run e2e      # interfaz, en el Chrome ya instalado
```

Las de Python cubren las decisiones que romperian en silencio: las reglas de
limpieza, las variables construidas y el contrato del JSON que consume el
panel. Las de extremo a extremo comprueban que la interfaz muestre lo que el
cuaderno produjo, que no falle en consola, que no se desplace en horizontal en
movil y que degrade a su estado vacio cuando los datos no estan.

Playwright usa `channel: 'chrome'` contra el navegador ya instalado, asi que no
descarga nada.

## Flujo de trabajo con Git

El repositorio sigue Git Flow: `main` siempre desplegable, `develop` como
integracion, y una rama por cambio. Los merges son `--no-ff` para que cada
cambio quede como un bloque legible en el historial, y cada version llega a
`main` etiquetada.

Este es el historial real del repositorio, no un ejemplo:

```mermaid
gitGraph
   commit id: "chore: scaffold CanastaOculta with str..."
   commit id: "+2 commits mas"
   commit id: "chore: remove the framework default re..."
   branch develop
   branch feature/pivot-association-rules
   commit id: "feat: pivot to association rules over ..."
   checkout develop
   merge feature/pivot-association-rules
   checkout main
   merge develop tag: "PublicBasket with 1305 rul..."
```

## Autor

**Daniel Yataco Blas** — [GitHub](https://github.com/danielyatacoblas)

## Licencia

Codigo bajo licencia propietaria: puede verse con fines de evaluacion
profesional, pero no copiarse ni reutilizarse sin autorizacion escrita.
Ver [LICENSE](LICENSE).
