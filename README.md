# BasketInsights — Perfiles de consumo de los hogares peruanos

Que perfiles de consumo existen y que productos se compran juntos.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Interfaz-Laravel-0b7f59" alt="Interfaz">
  <img src="https://img.shields.io/badge/Licencia-Propietaria-red" alt="Licencia">
</p>

## Estado

El cuaderno esta listo para ejecutarse. El entrenamiento aun no se ha corrido.

## Que responde

Que perfiles de consumo existen y que productos se compran juntos.

**Fuente de datos:** Microdatos de la ENAHO del INEI

**Tecnica central:** Segmentacion no supervisada y reglas de asociacion

## Umbral declarado antes de entrenar

> Silueta media mayor o igual a 0,25 y estabilidad sobre remuestreo mayor a 0,70.

El umbral se fija **antes** de ver resultados. Si el modelo no lo alcanza, se
documenta el resultado negativo y no se publica como si funcionara.

## Estructura

```
household-basket-mining/
├── datos/crudo/            descargado por script, no versionado
├── scripts/
│   ├── descargar_datos.py  descarga reproducible
│   └── render_diagrams.py  genera los diagramas del README
├── notebooks/              cuaderno de analisis y entrenamiento
├── modelo/                 artefactos entrenados
├── panel/                  interfaz en Laravel
└── diagrams/               especificacion y diagramas generados
```

## Como reproducirlo

```bash
pip install -r requirements.txt
python scripts/descargar_datos.py
jupyter notebook notebooks/
```

El panel **no entrena nada**: consume los archivos que produce el cuaderno, por
lo que abre al instante y se despliega como sitio estatico.

## Como se conecta el analisis con el panel

El cuaderno entrena y escribe `panel/datos/*.json`; el panel solo los lee y dibuja. Detalle en [docs/CONEXION.md](docs/CONEXION.md).

Para ver el diseno sin instalar nada:

```bash
python -m http.server 8000 --directory panel
```

y abrir `http://localhost:8000/preview.html`.

## Autor

**Daniel Yataco Blas** — [GitHub](https://github.com/danielyatacoblas)

## Licencia

Codigo bajo licencia propietaria: puede verse con fines de evaluacion
profesional, pero no copiarse ni reutilizarse sin autorizacion escrita.
Ver [LICENSE](LICENSE).
