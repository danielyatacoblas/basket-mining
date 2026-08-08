"""Descarga los datos de PublicBasket.

Fuente: ordenes de compra de bienes del Gobierno Regional de San Martin,
publicadas en el Portal de Datos Abiertos del Estado.

El portal responde 418 a los clientes que no se identifican como navegador,
de ahi la cabecera User-Agent.
"""

from pathlib import Path
import urllib.request

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "datos" / "crudo"
CABECERAS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

FUENTES: dict[str, str] = {
    "ordenes_compra.csv":
        "https://www.datosabiertos.gob.pe/sites/default/files/ORDEN_COMPRA.csv",
}


def descargar(nombre: str, url: str) -> None:
    destino = DESTINO / nombre
    if destino.exists() and destino.stat().st_size > 0:
        print(f"  {nombre:22} ya estaba ({destino.stat().st_size / 1024:.0f} KB)")
        return
    peticion = urllib.request.Request(url, headers=CABECERAS)
    # Se escribe por bloques: el archivo pasa de 130 MB.
    with urllib.request.urlopen(peticion, timeout=1800) as respuesta, \
            open(destino, "wb") as archivo:
        while bloque := respuesta.read(1 << 20):
            archivo.write(bloque)
    print(f"  {nombre:22} descargado ({destino.stat().st_size / 1024:.0f} KB)")


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    for nombre, url in FUENTES.items():
        try:
            descargar(nombre, url)
        except Exception as error:
            print(f"  {nombre:22} FALLO: {error}")


if __name__ == "__main__":
    main()
