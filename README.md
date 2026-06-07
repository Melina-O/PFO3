# PFO 3 — Sistema Distribuido Cliente-Servidor (Sockets + RabbitMQ)

Trabajo práctico de la materia **Programación sobre Redes**. Se rediseña una
aplicación como sistema distribuido siguiendo el modelo **cliente-servidor**,
usando **sockets TCP**, un **pool de hilos** dentro del servidor, **RabbitMQ**
como cola de mensajes para auditoría entre servidores y **PostgreSQL / S3**
como almacenamiento distribuido (a integrar en próximas iteraciones).

## Arquitectura

![Arquitectura](diagrama_arquitectura.png)

- **Clientes** (terminal interactiva) → se conectan vía socket TCP.
- **Balanceador de carga** (Nginx / HAProxy) → reparte conexiones entre
  varios servidores.
- **Servidores** → cada cliente es atendido en un hilo independiente
  (`threading.Thread`); las tareas se procesan en un `ThreadPoolExecutor`
  de 4 workers compartido por todos los hilos.
- **RabbitMQ** → dos colas: `tareas` (mensajes entrantes) y `resultados`
  (respuestas procesadas). Cada servidor publica en ambas, permitiendo
  auditoría o consumo por otros servicios.
- **Almacenamiento distribuido** → PostgreSQL para datos relacionales,
  S3 para objetos/archivos (a integrar en próximas iteraciones).

## Estructura del repositorio
pfo3/
├── servidor.py
├── cliente.py
├── requirements.txt
├── diagrama_arquitectura.png
└── README.md

## Requisitos

- Python 3.10+
- RabbitMQ corriendo en `localhost:5672`

### Levantar RabbitMQ con Docker

```bash
docker run -d --name rabbit -p 5672:5672 -p 15672:15672 rabbitmq:3-management
```

Panel de administración: http://localhost:15672 (user/pass: `guest/guest`).

### Instalar dependencias

```bash
python -m venv .venv
source .venv/bin/activate      # Linux / macOS
.venv\Scripts\activate         # Windows (PowerShell)
pip install -r requirements.txt
```

## Para ejecutarlo

**Terminal 1 — Servidor**

Linux / macOS:
```bash
python servidor.py
```
Windows (PowerShell):
```powershell
python servidor.py
```

**Terminal 2 — Cliente**
```bash
python cliente.py
```

Se abre un menú interactivo; elegís la operación y completás los datos pedidos.

## Protocolo

Cada mensaje es una línea de texto con campos separados por `|`.

| Mensaje (Cliente → Servidor) | Respuesta (Servidor → Cliente) |
|------------------------------|--------------------------------|
| mayusculas\|hola mundo       | HOLA MUNDO                     |
| longitud\|hola mundo         | 11                             |
| duplicar\|hola\|3            | holaholahola                   |
| potencia\|2\|10              | 1024                           |
| esperar\|5                   | Esperé 5 segundos              |

Tipos de operación soportados:

| operación    | formato                     | descripción                              |
|--------------|-----------------------------|------------------------------------------|
| `mayusculas` | `mayusculas\|texto`         | Convierte el texto a mayúsculas          |
| `longitud`   | `longitud\|texto`           | Devuelve la longitud del texto           |
| `duplicar`   | `duplicar\|texto\|n`        | Repite el texto n veces                  |
| `potencia`   | `potencia\|base\|exponente` | Calcula base^exponente                   |
| `esperar`    | `esperar\|segundos`         | Simula procesamiento lento (sleep)       |

## Probar la concurrencia

Abrir dos terminales con `python cliente.py` y mandar desde ambos una tarea
`esperar` con `5` segundos casi al mismo tiempo. Ambas respuestas llegan en
~5 segundos (no 10), demostrando que el pool de hilos del servidor procesa
en paralelo.

## Comunicación entre servidores (RabbitMQ)

Cada tarea procesada se publica en dos colas:

- **`tareas`** — recibe el mensaje original tal como lo envió el cliente.
- **`resultados`** — recibe la respuesta calculada por el servidor.

Esto permite que otros servidores o servicios consuman las colas para
replicación, auditoría o procesamiento posterior. Se puede inspeccionar
en el panel web de RabbitMQ (http://localhost:15672 → Queues).