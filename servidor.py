"""
PFO 3 - Servidor (versión alternativa)
Usa multiprocessing.Pool para distribuir tareas y RabbitMQ con dos colas
separadas (una para enviar, otra para recibir resultados).
"""
import socket
import multiprocessing
import pika
import time 

HOST = "0.0.0.0"
PUERTO = 5000
COLA_ENTRADA = "tareas"
COLA_SALIDA = "resultados"


def procesar(mensaje):
    """Procesa una tarea con formato 'operacion|dato1|dato2'."""
    partes = mensaje.split("|")
    op = partes[0]

    if op == "mayusculas":
        return partes[1].upper()
    if op == "longitud":
        return str(len(partes[1]))
    if op == "duplicar":
        return partes[1] * int(partes[2])
    if op == "potencia":
        return str(int(partes[1]) ** int(partes[2]))
    if op == "esperar":
        segundos = int(partes[1])
        time.sleep(segundos)
        return f"Esperé {segundos} segundos"
    return "ERROR: operacion desconocida"


def atender_cliente(conn, addr):
    print(f"[{time.strftime('%H:%M:%S')}] [+] Cliente {addr}")
    try:
        with conn:
            # conexión a RabbitMQ
            mq = pika.BlockingConnection(pika.ConnectionParameters("localhost"))
            canal = mq.channel()
            canal.queue_declare(queue=COLA_ENTRADA)
            canal.queue_declare(queue=COLA_SALIDA)

            mensaje = conn.recv(1024).decode("utf-8").strip()
            print(f"\trecibido: {mensaje}")

            # publicamos la tarea en la cola
            canal.basic_publish(exchange="", routing_key=COLA_ENTRADA, body=mensaje)

            # procesamos (en un proceso aparte del pool)
            with multiprocessing.Pool(processes=4) as pool:
                resultado = pool.apply(procesar, (mensaje,))

            # publicamos el resultado en la cola de salida
            canal.basic_publish(exchange="", routing_key=COLA_SALIDA, body=resultado)

            # respondemos al cliente
            conn.sendall(resultado.encode("utf-8"))
            print(f"\trespuesta: {resultado}")
            mq.close()
    except Exception as e:
        print(f"\tERROR: {e}")
    finally:
        print(f"[{time.strftime('%H:%M:%S')}] [-] Cliente {addr} desconectado")


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((HOST, PUERTO))
        srv.listen()
        print(f"Servidor escuchando en {HOST}:{PUERTO}")

        try:
            while True:
                conn, addr = srv.accept()
                # cada cliente se atiende en un proceso independiente
                p = multiprocessing.Process(target=atender_cliente, args=(conn, addr))
                p.start()
        except KeyboardInterrupt:
            print("\nApagando...")


if __name__ == "__main__":
	main()

