from archivos import leer_archivo

def menu():
    while True:
        print("\n===== SISTEMA DE INVENTARIO =====")
        print("1. Leer archivo .inv")
        print("2. Salir")

        opcion = input("Seleccione una opcion: ")

        if opcion == "1":
            leer_archivo()

        elif opcion == "2":
            print("\nPrograma finalizado.")
            break

        else:
            print("\nOpcion invalida. Intente nuevamente.")

if __name__ == "__main__":
    menu()