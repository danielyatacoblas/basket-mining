# Como se conecta el analisis con el panel

El cuaderno **extrae las reglas y segmenta**; el panel **solo muestra**. Laravel
no toca los datos crudos ni recalcula nada.

```
notebooks/01_canasta_publica.ipynb
            |
            |  escribe
            v
panel/storage/datos/resumen.json
            |
            |  lee
            v
app/Services/ResumenService  ->  PanelController  ->  resources/views/panel.blade.php
```

## Contrato de datos

| Clave | Uso en el panel |
|---|---|
| `metricas` | las cuatro tarjetas superiores |
| `titular` | la frase destacada bajo la cabecera |
| `analisis.criterios` | los dos criterios declarados, con su veredicto |
| `analisis.reglas.sobrevivientes` | las reglas que aguantan el anio reservado |
| `analisis.reglas.caidas` | las que no aguantan, publicadas aparte |
| `analisis.segmentacion` | numero de grupos, silueta, estabilidad y perfiles |
| `analisis.familias_frecuentes` | las barras de familias mas pedidas |
| `analisis.canastas` | la ficha de como se construyo la canasta |
| `generado` | la fecha del pie |

Ejemplo abreviado:

```json
{
  "analisis": {
    "nivel_producto": "NOMBRE_FAM",
    "criterios": [
      { "nombre": "Reglas que sobreviven a 2023",
        "detalle": "al menos 70% debe mantener lift >= 2 en el anio reservado",
        "logrado": "82.4%", "supera": true }
    ],
    "reglas": {
      "encontradas": 148, "sobreviven": 122, "anio_reservado": 2023,
      "sobrevivientes": [
        { "si_compra": "PAPELES BOND", "tambien_pide": "TONERS DE IMPRESION",
          "lift_2020_2022": 4.12, "lift_2023": 3.87, "sobrevive": true }
      ],
      "caidas": []
    },
    "segmentacion": {
      "centros": 285, "grupos": 4, "silueta": 0.31, "estabilidad": 0.78,
      "perfil": [{ "grupo": 0, "centros": 92,
                   "gasta_mas_en": "Medicamentos, Material Medico" }]
    }
  }
}
```

## Por que el panel publica tambien las reglas que caen

`reglas.caidas` no es un anexo tecnico. Son exactamente las reglas que un
informe descuidado publicaria como hallazgo: lift alto en los anios con que se
buscaron, y sin valor en el anio siguiente. Ensenarlas al lado de las que
aguantan es lo que convierte el bloque en una prueba y no en una lista de
curiosidades.

## Por que la segmentacion muestra silueta y estabilidad juntas

Cualquier algoritmo de agrupamiento devuelve grupos aunque no los haya. La
silueta dice si estan separados; la estabilidad, si vuelven a salir los mismos
al quitar un 20% de los centros al azar. Publicar el numero de grupos sin las
dos cifras seria presentar una particion arbitraria como un descubrimiento.

## Por que las rutas de los estaticos no usan `asset()`

`asset()` antepone `APP_URL`, que en desarrollo apunta a `http://localhost` y no
al puerto donde corre el servidor. La vista usa rutas relativas a la raiz
(`/diseno.css`, `/favicon.svg`), que funcionan en cualquier host y puerto.

## Que pasa si el archivo no existe

`ResumenService::obtener()` devuelve la forma vacia y la vista muestra un aviso
explicando que hay que ejecutar el cuaderno. **Nunca queda en blanco ni lanza un
error.** El merge contra la forma vacia garantiza ademas que la vista reciba
todas las claves aunque el JSON venga incompleto.

## Levantar el panel

```bash
cd panel
composer install
php artisan serve      # http://localhost:8000
```

`artisan serve` sirve los estaticos correctamente. Si se usa el servidor
embebido de PHP a mano, hay que lanzarlo **sin** script de router
(`php -S 127.0.0.1:8000 -t public`), porque pasarle `public/index.php` haria que
Laravel intercepte tambien las peticiones de CSS y las rechace.
