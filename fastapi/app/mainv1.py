from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from pymongo import MongoClient
from bson import ObjectId
import os

#  MongoDB connection 
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(MONGO_URL)
db = client["estudiantes"]
collection = db["estudiantes"]


app = FastAPI()

# Pydantic models 
class EstudianteIn(BaseModel):
    nombre: str
    fecha_nacimiento: str   # YYYY-MM-DD
    materias: str           # materia, materia, materia

class EstudianteOut(BaseModel):
    id: str
    nombre: str
    fecha_nacimiento: str
    materias: List[str]


def estudiante_helper(estudiante) -> dict:
    return {
        "id": str(estudiante["_id"]),
        "nombre": estudiante["nombre"],
        "fecha_nacimiento": estudiante["fecha_nacimiento"],
        "materias": estudiante["materias"],
    }


@app.get("/estudiantes", response_model=List[EstudianteOut])
def listar_estudiantes():
    estudiantes = [estudiante_helper(e) for e in collection.find()]
    return estudiantes


@app.post("/estudiantes", response_model=EstudianteOut)
def crear_estudiante(est: EstudianteIn):
    
    materias_lista = [m.strip() for m in est.materias.split(",")]

    nuevo = {
        "nombre": est.nombre,
        "fecha_nacimiento": est.fecha_nacimiento,
        "materias": materias_lista
    }

    result = collection.insert_one(nuevo)
    estudiante = collection.find_one({"_id": result.inserted_id})

    if not estudiante:
        raise HTTPException(status_code=500, detail="Error inserting student")

    return estudiante_helper(estudiante)
