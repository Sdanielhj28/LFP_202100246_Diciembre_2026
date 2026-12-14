from pathlib import Path

def leer_archivo():
    ruta = Path(__file__).resolve().parent / "inventario.inv"

    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            print("\n--- CONTENIDO DEL INVENTARIO ---")

            for linea in archivo:
                print(linea.strip())

    except FileNotFoundError:
        print("\nError: El archivo inventario.inv no existe.")

    except Exception as error:
        print(f"\nError al leer el archivo: {error}")