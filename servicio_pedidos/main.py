import os, pika, httpx, json, time
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import sessionmaker, Session, declarative_base

app = FastAPI(title="Servicio Pedidos UNACH")

engine = create_engine(os.getenv("DATABASE_URL"))
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Pedido(Base):
    __tablename__ = "registro_pedidos"
    id = Column(Integer, primary_key=True)
    cliente_id = Column(Integer)
    item = Column(String(100))
    precio_unidad = Column(Float)

@app.on_event("startup")
def startup():
    for i in range(10):
        try: Base.metadata.create_all(bind=engine); break
        except: time.sleep(5)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

@app.post("/pedidos/")
async def generar_pedido(c_id: int, producto: str, precio: float, db: Session = Depends(get_db)):
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{os.getenv('URL_CLIENTES')}/clientes/{c_id}")
            if resp.status_code != 200: raise HTTPException(status_code=400, detail="Cliente inexistente")
        except: raise HTTPException(status_code=503, detail="Servicio Clientes caído")

    nuevo = Pedido(cliente_id=c_id, item=producto, precio_unidad=precio)
    db.add(nuevo); db.commit(); db.refresh(nuevo)

    # Notificar a RabbitMQ
    conn = pika.BlockingConnection(pika.URLParameters(os.getenv("RABBITMQ_URL")))
    ch = conn.channel()
    ch.queue_declare(queue='unach_orders', durable=True)
    ch.basic_publish(exchange='', routing_key='unach_orders', body=json.dumps({"c_id": c_id}))
    conn.close()
    return nuevo

# --- NUEVAS FUNCIONES: EDITAR Y ELIMINAR ---

@app.put("/pedidos/{id}")
def actualizar_pedido(id: int, producto: str = None, precio: float = None, db: Session = Depends(get_db)):
    pedido = db.query(Pedido).filter(Pedido.id == id).first()
    if not pedido: raise HTTPException(status_code=404, detail="Pedido no encontrado")
    if producto: pedido.item = producto
    if precio: pedido.precio_unidad = precio
    db.commit()
    db.refresh(pedido)
    return pedido

@app.delete("/pedidos/{id}")
def borrar_pedido(id: int, db: Session = Depends(get_db)):
    pedido = db.query(Pedido).filter(Pedido.id == id).first()
    if not pedido: raise HTTPException(status_code=404, detail="Pedido no encontrado")
    db.delete(pedido)
    db.commit()
    return {"status": "success", "message": f"Pedido {id} eliminado"}