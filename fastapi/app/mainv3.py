from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import os

# --- MongoDB connection ---
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(MONGO_URL)
db = client["estudiantes"]
collection = db["estudiantes"]

# --- FastAPI app ---
app = FastAPI()

# --- Pydantic models ---
class EstudianteIn(BaseModel):
    nombre: str
    fecha_nacimiento: str   # Input format: "YYYY-MM-DD"
    materias: str           # Comma-separated string

class EstudianteOut(BaseModel):
    id: str
    nombre: str
    fecha_nacimiento: str   # Returned as string ISO format
    materias: List[str]

# --- Helpers ---
def estudiante_helper(estudiante) -> dict:
    return {
        "id": str(estudiante["_id"]),
        "nombre": estudiante["nombre"],
        # Convertimos fecha de datetime -> string ISO "YYYY-MM-DD"
        "fecha_nacimiento": estudiante["fecha_nacimiento"].strftime("%Y-%m-%d"),
        "materias": estudiante["materias"],
    }

# --- GET: List all students ---
@app.get("/estudiantes", response_model=List[EstudianteOut])
def listar_estudiantes():
    estudiantes = [estudiante_helper(e) for e in collection.find()]
    return estudiantes

# --- POST: Insert new student ---
@app.post("/estudiantes", response_model=EstudianteOut)
def crear_estudiante(est: EstudianteIn):
    # Convert materias string -> list
    materias_lista = [m.strip() for m in est.materias.split(",")]

    # Convert fecha_nacimiento string -> datetime
    try:
        fecha_dt = datetime.strptime(est.fecha_nacimiento, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Formato de fecha inválido. Usa YYYY-MM-DD")

    nuevo = {
        "nombre": est.nombre,
        "fecha_nacimiento": fecha_dt,   # 👈 Guardado como Date en Mongo
        "materias": materias_lista
    }

    result = collection.insert_one(nuevo)
    estudiante = collection.find_one({"_id": result.inserted_id})

    if not estudiante:
        raise HTTPException(status_code=500, detail="Error al insertar estudiante")

    return estudiante_helper(estudiante)
