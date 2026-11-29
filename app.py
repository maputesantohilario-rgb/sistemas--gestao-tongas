from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
import sqlite3, os
from datetime import datetime

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key="tonga-segredo-123")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "tongas.db")

os.makedirs(os.path.join(BASE_DIR, "static"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "templates"), exist_ok=True)

app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

def conn_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = conn_db()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS produtos (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, categoria TEXT, preco REAL, descricao TEXT, foto TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS vendas (id INTEGER PRIMARY KEY AUTOINCREMENT, produto TEXT, preco REAL, quem TEXT, cliente TEXT, data TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS trabalhadores (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, user TEXT, senha TEXT)")
    cur.execute("SELECT COUNT(*) FROM produtos")
    if cur.fetchone()[0] == 0:
        produtos = [
            ("Burger Classico","Burgers",150,"Burger com queijo","burger.jpg"),
            ("Burger Duplo","Burgers",220,"Dois hamburgueres","burger.jpg"),
            ("Tosta Mista","Tostas",120,"Queijo e fiambre","tosta.jpg"),
            ("Wrap Frango","Wraps",180,"Frango grelhado","wrap.jpg"),
            ("Pizza Margherita","Pizzas",350,"Molho e queijo","pizza.jpg"),
            ("Sumo Natural","Bebidas",80,"Laranja natural","sumo.jpg"),
        ]
        cur.executemany("INSERT INTO produtos (nome,categoria,preco,descricao,foto) VALUES (?,?,?,?,?)", produtos)
    cur.execute("SELECT COUNT(*) FROM trabalhadores")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO trabalhadores (nome,user,senha) VALUES (?,?,?)", ("Felix","felix","1234"))
    conn.commit()
    conn.close()

init_db()

def get_dados():
    conn = conn_db()
    produtos = [dict(r) for r in conn.execute("SELECT * FROM produtos ORDER BY id DESC")]
    vendas = [dict(r) for r in conn.execute("SELECT * FROM vendas ORDER BY id DESC LIMIT 50")]
    trabalhadores = [dict(r) for r in conn.execute("SELECT * FROM trabalhadores")]
    total = conn.execute("SELECT COALESCE(SUM(preco),0) FROM vendas").fetchone()[0]
    conn.close()
    return produtos, vendas, trabalhadores, total

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    produtos, vendas, trabalhadores, total = get_dados()
    return templates.TemplateResponse("index.html", {"request": request, "pagina": "cliente", "produtos": produtos, "vendas": vendas, "trabalhadores": trabalhadores, "total": total, "qtd": len(vendas), "nome": request.session.get("nome"), "admin": request.session.get("admin")})

@app.get("/trabalhador", response_class=HTMLResponse)
async def trabalhador(request: Request):
    if not request.session.get("nome"):
        return templates.TemplateResponse("index.html", {"request": request, "pagina": "login", "titulo": "Login Trabalhador", "action": "/login_trab"})
    produtos, vendas, trabalhadores, total = get_dados()
    return templates.TemplateResponse("index.html", {"request": request, "pagina": "trabalhador", "produtos": produtos, "vendas": vendas, "nome": request.session.get("nome"), "total": total})

@app.get("/admin", response_class=HTMLResponse)
async def admin(request: Request):
    if not request.session.get("admin"):
        return templates.TemplateResponse("index.html", {"request": request, "pagina": "login", "titulo": "Login Dono", "action": "/login_admin"})
    produtos, vendas, trabalhadores, total = get_dados()
    return templates.TemplateResponse("index.html", {"request": request, "pagina": "admin", "produtos": produtos, "vendas": vendas, "trabalhadores": trabalhadores, "total": total, "qtd": len(vendas), "admin": True})

@app.post("/login_trab")
async def login_trab(request: Request):
    form = await request.form()
    user = form.get("user")
    senha = form.get("pass")
    conn = conn_db()
    t = conn.execute("SELECT * FROM trabalhadores WHERE user=? AND senha=?", (user, senha)).fetchone()
    conn.close()
    if t:
        request.session["nome"] = t["nome"]
    return RedirectResponse("/trabalhador", status_code=303)

@app.post("/login_admin")
async def login_admin(request: Request):
    form = await request.form()
    user = form.get("user")
    senha = form.get("pass")
    if user == "admin" and senha == "tonga123":
        request.session["admin"] = True
    return RedirectResponse("/admin", status_code=303)

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)

@app.post("/admin/add_produto")
async def add_produto(nome: str = Form(...), categoria: str = Form(...), preco: float = Form(...), descricao: str = Form(""), foto: str = Form("")):
    conn = conn_db()
    conn.execute("INSERT INTO produtos (nome,categoria,preco,descricao,foto) VALUES (?,?,?,?,?)", (nome, categoria, preco, descricao, foto))
    conn.commit(); conn.close()
    return RedirectResponse("/admin", status_code=303)

@app.get("/admin/del_produto/{pid}")
async def del_produto(pid: int):
    conn = conn_db()
    conn.execute("DELETE FROM produtos WHERE id=?", (pid,)); conn.commit(); conn.close()
    return RedirectResponse("/admin", status_code=303)

@app.post("/admin/add_trab")
async def add_trab(nome: str = Form(...), user: str = Form(...), senha: str = Form(...)):
    conn = conn_db()
    conn.execute("INSERT INTO trabalhadores (nome,user,senha) VALUES (?,?,?)", (nome, user, senha))
    conn.commit(); conn.close()
    return RedirectResponse("/admin", status_code=303)

@app.get("/admin/del_trab/{tid}")
async def del_trab(tid: int):
    conn = conn_db()
    conn.execute("DELETE FROM trabalhadores WHERE id=?", (tid,)); conn.commit(); conn.close()
    return RedirectResponse("/admin", status_code=303)

@app.get("/admin/limpar")
async def limpar():
    conn = conn_db()
    conn.execute("DELETE FROM vendas"); conn.commit(); conn.close()
    return RedirectResponse("/admin", status_code=303)

@app.post("/vender")
async def vender(request: Request):
    data = await request.json()
    conn = conn_db()
    conn.execute("INSERT INTO vendas (produto,preco,quem,cliente,data) VALUES (?,?,?,?,?)", (data.get("produto"), data.get("preco"), request.session.get("nome","Cliente"), data.get("cliente",""), datetime.now().strftime("%d/%m %H:%M")))
    conn.commit(); conn.close()
    return {"ok": True}
