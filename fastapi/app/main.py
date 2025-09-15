from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from bson import ObjectId
from pydantic import BaseModel
from typing import List
from datetime import datetime
import os

# --- MongoDB connection ---
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(MONGO_URL)
db = client["alumnos"]
collection = db["alumnos"]

# --- FastAPI app ---
app = FastAPI()

# --- CORS middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # puedes restringir a ["http://localhost:8090"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic models ---
class EstudianteIn(BaseModel):
    nombre: str
    fecha_nacimiento: str   # "YYYY-MM-DD"
    materias: str

class EstudianteOut(BaseModel):
    id: str
    nombre: str
    fecha_nacimiento: str
    materias: List[str]

# --- Helper ---
def estudiante_helper(estudiante) -> dict:
    return {
        "id": str(estudiante["_id"]),
        "nombre": estudiante["nombre"],
        "fecha_nacimiento": estudiante["fecha_nacimiento"].strftime("%Y-%m-%d"),
        "materias": estudiante["materias"],
    }

# --- GET all students ---
@app.get("/estudiantes", response_model=List[EstudianteOut])
def listar_estudiantes():
    return [estudiante_helper(e) for e in collection.find()]

# --- POST new student ---
@app.post("/estudiantes", response_model=EstudianteOut)
def crear_estudiante(est: EstudianteIn):
    materias_lista = [m.strip() for m in est.materias.split(",")]
    try:
        fecha_dt = datetime.strptime(est.fecha_nacimiento, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Formato de fecha inválido (usa YYYY-MM-DD)")

    nuevo = {
        "nombre": est.nombre,
        "fecha_nacimiento": fecha_dt,
        "materias": materias_lista
    }

    result = collection.insert_one(nuevo)
    estudiante = collection.find_one({"_id": result.inserted_id})
    return estudiante_helper(estudiante)

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/mensajito")
def read_root():
    return {"Hello": "World chucho"}