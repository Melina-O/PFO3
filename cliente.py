# cliente.py
"""
PFO 3 - Cliente 
Envía operaciones en formato 'operacion|dato1|dato2' separado por pipes.
"""
import socket

HOST = "127.0.0.1"
PUERTO = 5000


def enviar(mensaje):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PUERTO))
        s.sendall(mensaje.encode("utf-8"))
        respuesta = s.recv(1024).decode("utf-8")
        return respuesta


def menu():
    print("\n=== Cliente PFO 3 ===")
    print("1) Convertir a mayúsculas")
    print("2) Calcular longitud de texto")
    print("3) Duplicar texto N veces")
    print("4) Potencia (base^exponente)")
    print("5) Esperar N segundos")
    print("0) Salir")
    opcion = input("Opción: ").strip()

    if opcion == "1":
        texto = input("Texto: ")
        return f"mayusculas|{texto}"
    if opcion == "2":
        texto = input("Texto: ")
        return f"longitud|{texto}"
    if opcion == "3":
        texto = input("Texto: ")
        n = input("Cuántas veces: ")
        return f"duplicar|{texto}|{n}"
    if opcion == "4":
        b = input("Base: ")
        e = input("Exponente: ")
        return f"potencia|{b}|{e}"
    if opcion == "5":
        n = input("Segundos a esperar: ")
        return f"esperar|{n}"
    return None


def main():
    while True:
        mensaje = menu()
        if mensaje is None:
            print("Chau!")
            break
        try:
            print(f"-> Enviando: {mensaje}")
            print(f"<- Respuesta: {enviar(mensaje)}")
        except ConnectionRefusedError:
            print(f"ERROR: no hay servidor en {HOST}:{PUERTO}")


if __name__ == "__main__":
    main()
