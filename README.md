# Actividad 3.1: Microservicios Clientes y Pedidos - UNACH
**Estudiante:** Mauricio Alexander Gonzalez Dionicio  
**Matrícula:** 100016578  
**Materia:** Taller de Desarrollo 4  
**Catedrático:** Dr. Luis Gutiérrez Alfaro  

## 📌 Descripción del Proyecto
Este proyecto consiste en un sistema distribuido de dos microservicios desarrollado con **FastAPI**. El objetivo es demostrar la interoperabilidad entre servicios utilizando diferentes motores de base de datos y mecanismos de comunicación tanto síncronos como asíncronos.

### Arquitectura Técnica:
* **Microservicio Clientes:** Gestiona el registro de usuarios. Utiliza **MySQL** para la persistencia.
* **Microservicio Pedidos:** Gestiona la creación de órdenes. Utiliza **PostgreSQL** para la persistencia.
* **Comunicación HTTP (Síncrona):** El servicio de Pedidos valida la existencia de un cliente consultando al servicio de Clientes antes de procesar una orden.
* **Comunicación RabbitMQ (Asíncrona):** Al crear un pedido, se envía un mensaje a una cola; el servicio de Clientes consume este mensaje para incrementar el contador de compras del usuario de forma automática.

---

## 🚀 Requisitos para Ejecución
1.  **Docker Desktop** (instancia de Docker Engine corriendo).
2.  **Git** (para clonar el repositorio).

---

## 🛠️ Instalación y Despliegue
Desde la terminal en tu Mac, sigue estos pasos:

1.  Clona el repositorio:
    ```bash
    git clone https://github.com/Mauricio2410/mircroservicios.git
    cd mircroservicios
    ```

2.  Construye y levanta los contenedores:
    ```bash
    docker-compose up --build
    ```

3.  Una vez finalizado el proceso, los servicios estarán disponibles en:
    * **Documentación Clientes:** [http://localhost:8001/docs](http://localhost:8001/docs)
    * **Documentación Pedidos:** [http://localhost:8002/docs](http://localhost:8002/docs)
    * **Panel de RabbitMQ:** [http://localhost:15672](http://localhost:15672) (User: `guest` | Pass: `guest`)

---

## 🧪 Procedimiento de Prueba (Paso a Paso)

Para verificar la integración total del sistema, realice lo siguiente:

1.  **Crear Cliente:** En el puerto **8001**, use el método `POST /clientes/` para registrar un usuario. Note el `id` asignado.
2.  **Crear Pedido:** En el puerto **8002**, use el método `POST /pedidos/`. Ingrese el `c_id` del cliente creado. El sistema validará al cliente vía HTTP y registrará la compra.
3.  **Verificar Evento:** Regrese al puerto **8001** y consulte el cliente mediante `GET /clientes/{id}`. Observará que el campo `total_ordenes` ha incrementado a 1, confirmando que el mensaje de **RabbitMQ** fue procesado exitosamente.
4.  **Gestión de Datos (CRUD):** Puede utilizar los métodos `PUT` y `DELETE` en ambos servicios para editar o eliminar registros de las bases de datos MySQL y PostgreSQL.

---

## 📂 Estructura del Repositorio
* `servicios_clientes/`: Código fuente, Dockerfile y dependencias del servicio MySQL.
* `servicio_pedidos/`: Código fuente, Dockerfile y dependencias del servicio PostgreSQL.
* `docker-compose.yml`: Orquestador de servicios, bases de datos y broker de mensajería.