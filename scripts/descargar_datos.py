"""Descarga los datos de CanastaOculta.

Fuente: Microdatos de la ENAHO del INEI

Completar FUENTES con las URL definitivas antes de ejecutar. El portal de datos
abiertos responde 418 a clientes que no se identifican como navegador, por eso
la cabecera.
"""

from pathlib import Path
import urllib.request

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "datos" / "crudo"
CABECERAS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

FUENTES: dict[str, str] = {
    # "nombre_archivo.csv": "https://...",
}


def descargar(nombre: str, url: str) -> None:
    destino = DESTINO / nombre
    if destino.exists():
        print(f"  {nombre:38} ya estaba")
        return
    peticion = urllib.request.Request(url, headers=CABECERAS)
    with urllib.request.urlopen(peticion, timeout=300) as respuesta:
        destino.write_bytes(respuesta.read())
    print(f"  {nombre:38} descargado ({destino.stat().st_size / 1024:.0f} KB)")


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    if not FUENTES:
        print("Completar FUENTES en este script antes de ejecutarlo.")
        return
    for nombre, url in FUENTES.items():
        try:
            descargar(nombre, url)
        except Exception as error:
            print(f"  {nombre:38} FALLO: {error}")


if __name__ == "__main__":
    main()
