# Como se conecta el analisis con el panel

El cuaderno **entrena y calcula**; el panel **solo muestra**. No hay servidor de
modelos ni computo en la interfaz.

```
notebooks/*.ipynb          panel/datos/                panel/
  entrena y evalua    ->     resumen.json        ->     lee y dibuja
                             filas.json
```

## Contrato de datos

El cuaderno escribe siempre estos dos archivos:

| Archivo | Contenido |
|---|---|
| `panel/datos/resumen.json` | `metricas` (tarjetas superiores) y `filas` (tabla) |
| `panel/datos/modelo.json` | metricas de evaluacion y si supero el umbral |

Ejemplo minimo de `resumen.json`:

```json
{
  "metricas": { "registros": "10.121", "periodo": "2020-2023",
                "cobertura": "25 regiones", "metrica": "2,01" },
  "filas": [ { "nombre": "...", "valor": 123 } ]
}
```

Mientras no exista el archivo, el panel muestra guiones y un aviso. **Nunca
falla ni queda en blanco.**

## Ver el diseno ahora mismo

```bash
python -m http.server 8000 --directory panel
```

Y abrir `http://localhost:8000/preview.html`. No requiere instalar dependencias.

## Construir el panel definitivo

Las dependencias de la interfaz **no vienen instaladas** para no ocupar disco.
Cuando el modelo este listo:

```bash
cd panel && npm install && npm start     # Angular o Vue
cd panel && composer install && php artisan serve   # Laravel
```
