from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import sqlite3
import os

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "tongas.db")

# Cria pasta static se não existir
os.makedirs(os.path.join(BASE_DIR, "static"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "templates"), exist_ok=True)

app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS pessoas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            tipo TEXT,
            notas TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT * FROM pessoas ORDER BY id DESC")
    pessoas = cur.fetchall()
    conn.close()
    return templates.TemplateResponse("index.html", {"request": request, "pessoas": pessoas})

@app.get("/pessoas", response_class=HTMLResponse)
async def listar_pessoas(request: Request):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT * FROM pessoas ORDER BY id DESC")
    pessoas = cur.fetchall()
    conn.close()
    return templates.TemplateResponse("pessoas.html", {"request": request, "pessoas": pessoas})

@app.post("/pessoas/add")
async def add_pessoa(nome: str = Form(...), telefone: str = Form(""), tipo: str = Form("Cliente"), notas: str = Form("")):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("INSERT INTO pessoas (nome, telefone, tipo, notas) VALUES (?,?,?,?)", (nome, telefone, tipo, notas))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/pessoas", status_code=303)

@app.get("/pessoas/delete/{pessoa_id}")
async def delete_pessoa(pessoa_id: int):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("DELETE FROM pessoas WHERE id=?", (pessoa_id,))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/pessoas", status_code=303)
