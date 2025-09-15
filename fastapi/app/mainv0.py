from fastapi import FastAPI
from pymongo import MongoClient
import os
from bson import ObjectId

# --- MongoDB connection ---
MONGO_URL = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(MONGO_URL)
db = client["estudiantes"]
collection = db["estudiantes"]


app = FastAPI()

def estudiante_helper(estudiante) -> dict:
    return {
        "id": str(estudiante["_id"]),
        "nombre": estudiante["nombre"],
        "fecha_nacimiento": estudiante["fecha_nacimiento"],
        "materias": estudiante["materias"],
    }


@app.get("/estudiantes")
def listar_estudiantes():
    estudiantes = [estudiante_helper(e) for e in collection.find()]
    return estudiantes
