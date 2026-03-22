import os, pika, json, threading, time
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, Session, declarative_base

app = FastAPI(title="Servicio Clientes UNACH")

# Configuración de base de datos
engine = create_engine(os.getenv("DATABASE_URL"))
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Cliente(Base):
    __tablename__ = "registro_clientes"
    id = Column(Integer, primary_key=True, index=True)
    nombre_usuario = Column(String(100))
    email_institucional = Column(String(100), unique=True)
    total_ordenes = Column(Integer, default=0)

@app.on_event("startup")
def startup():
    for i in range(10):
        try:
            Base.metadata.create_all(bind=engine)
            break
        except: time.sleep(5)
    threading.Thread(target=procesar_mensajes, daemon=True).start()

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.post("/clientes/")
def registrar(nombre: str, email: str, db: Session = Depends(get_db)):
    nuevo = Cliente(nombre_usuario=nombre, email_institucional=email)
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@app.get("/clientes/{id}")
def consultar(id: int, db: Session = Depends(get_db)):
    user = db.query(Cliente).filter(Cliente.id == id).first()
    if not user: raise HTTPException(status_code=404, detail="No encontrado")
    return user

# --- NUEVAS FUNCIONES: EDITAR Y ELIMINAR ---

@app.put("/clientes/{id}")
def actualizar_cliente(id: int, nombre: str = None, email: str = None, db: Session = Depends(get_db)):
    cliente = db.query(Cliente).filter(Cliente.id == id).first()
    if not cliente: raise HTTPException(status_code=404, detail="Cliente no encontrado")
    if nombre: cliente.nombre_usuario = nombre
    if email: cliente.email_institucional = email
    db.commit()
    db.refresh(cliente)
    return cliente

@app.delete("/clientes/{id}")
def eliminar_cliente(id: int, db: Session = Depends(get_db)):
    cliente = db.query(Cliente).filter(Cliente.id == id).first()
    if not cliente: raise HTTPException(status_code=404, detail="Cliente no encontrado")
    db.delete(cliente)
    db.commit()
    return {"status": "success", "message": f"Cliente {id} eliminado"}

def procesar_mensajes():
    url = os.getenv("RABBITMQ_URL")
    while True:
        try:
            conn = pika.BlockingConnection(pika.URLParameters(url))
            ch = conn.channel()
            ch.queue_declare(queue='unach_orders', durable=True)
            def callback(ch, method, properties, body):
                data = json.loads(body)
                db = SessionLocal()
                c = db.query(Cliente).filter(Cliente.id == data['c_id']).first()
                if c:
                    c.total_ordenes += 1
                    db.commit()
                ch.basic_ack(delivery_tag=method.delivery_tag)
                db.close()
            ch.basic_consume(queue='unach_orders', on_message_callback=callback)
            ch.start_consuming()
        except: time.sleep(5)