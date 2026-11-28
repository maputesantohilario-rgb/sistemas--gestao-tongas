import os, re, io, hashlib, datetime
from typing import Optional, List, Dict
import pandas as pd
from fastapi import FastAPI, HTTPException, Depends, Query, UploadFile, File, Request
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, func, text
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session
from jose import jwt, JWTError
from bcrypt import hashpw, checkpw
from starlette.middleware.sessions import SessionMiddleware
import openpyxl

# --- NOVO ---
try:
    import fitz  # PyMuPDF - para ler PDF
    from docx import Document  # para ler Word
except Exception:
    fitz = None
    Document = None

# ============ CONFIG ============
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ADMIN_TELEFONE = os.getenv("ADMIN_TELEFONE", "840000000")
ADMIN_SENHA = os.getenv("ADMIN_SENHA", "Tongas12345")
ADMIN_NOME = os.getenv("ADMIN_NOME", "Admin TONGAS")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@tongas.co.mz")
SECRET = os.getenv("SECRET_KEY", "tongas-bbq-v3")
ALG = "HS256"
WPP_NUMERO = os.getenv("WPP_NUMERO", "258840000000")
WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER", WPP_NUMERO)

# Render usa /tmp ou DATABASE_URL - Render não guarda SQLite para sempre
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///" + os.path.join(BASE_DIR, "tongas_v3.db"))
# Render usa postgres:// -> corrigir para postgresql://
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "static", "imagem"), exist_ok=True)

# ============ APP ============
app = FastAPI(title="TONGAS BBQ - Gestão Completa")
app.add_middleware(SessionMiddleware, secret_key=SECRET)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ============ MODELOS ============
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    telefone = Column(String(30), unique=True, index=True, nullable=False)
    idade = Column(Integer, default=18)
    email = Column(String(120), default="")
    foto = Column(Text, default="")
    pais = Column(String(60), default="Moçambique")
    bairro = Column(String(100), default="")
    endereco = Column(String(200), default="")
    tipo = Column(String(30), default="Cliente")
    password_hash = Column(String(200), nullable=False)
    pontos = Column(Integer, default=0)
    active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    criado = Column(DateTime, default=datetime.datetime.utcnow)

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False, index=True)
    categoria = Column(String(60), default="Lanches")
    preco = Column(Float, default=0)
    custo = Column(Float, default=0)
    stock = Column(Integer, default=0)
    stock_minimo = Column(Integer, default=5)
    foto = Column(Text, default="")
    descricao = Column(Text, default="")
    ativo = Column(Boolean, default=True)
    criado = Column(DateTime, default=datetime.datetime.utcnow)

class Fornecedor(Base):
    __tablename__ = "fornecedores"
    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    telefone = Column(String(30), default="")
    produto = Column(String(100), default="")
    preco = Column(Float, default=0)
    localizacao = Column(String(150), default="")
    criado = Column(DateTime, default=datetime.datetime.utcnow)

class Compra(Base):
    __tablename__ = "compras"
    id = Column(Integer, primary_key=True)
    fornecedor_id = Column(Integer, ForeignKey("fornecedores.id"))
    fornecedor = Column(String(100), default="")
    produto = Column(String(100), default="")
    qtd = Column(Integer, default=0)
    preco_unitario = Column(Float, default=0)
    total = Column(Float, default=0)
    pagamento = Column(String(30), default="Dinheiro")
    data = Column(DateTime, default=datetime.datetime.utcnow)
    fornecedor_obj = relationship("Fornecedor", backref="compras", lazy="joined")

class Venda(Base):
    __tablename__ = "vendas"
    id = Column(Integer, primary_key=True)
    produto_id = Column(Integer, ForeignKey("products.id"))
    produto = Column(String(100), default="")
    qtd = Column(Integer, default=1)
    preco = Column(Float, default=0)
    total = Column(Float, default=0)
    custo_total = Column(Float, default=0)
    lucro = Column(Float, default=0)
    cliente = Column(String(100), default="Cliente Balcão")
    cliente_tel = Column(String(30), default="")
    pagamento = Column(String(40), default="M-Pesa")
    estado = Column(String(30), default="Paga")
    data_pagamento = Column(String(20), default="")
    data = Column(DateTime, default=datetime.datetime.utcnow)
    produto_obj = relationship("Product", backref="vendas", lazy="joined")

class Producao(Base):
    __tablename__ = "producao"
    id = Column(Integer, primary_key=True)
    produto_id = Column(Integer, ForeignKey("products.id"))
    produto = Column(String(100), default="")
    qtd = Column(Integer, default=0)
    obs = Column(String(200), default="")
    data = Column(DateTime, default=datetime.datetime.utcnow)

class Despesa(Base):
    __tablename__ = "despesas"
    id = Column(Integer, primary_key=True)
    descricao = Column(String(200), default="")
    valor = Column(Float, default=0)
    categoria = Column(String(60), default="Geral")
    data = Column(DateTime, default=datetime.datetime.utcnow)

class Encomenda(Base):
    __tablename__ = "encomendas"
    id = Column(Integer, primary_key=True)
    cliente = Column(String(100), default="")
    telefone = Column(String(30), default="")
    tipo = Column(String(100), default="")
    personalizacao = Column(Text, default="")
    data_entrega = Column(String(20), default="")
    hora_entrega = Column(String(20), default="")
    modo = Column(String(40), default="Levantamento")
    sinal = Column(String(60), default="Ainda não paguei")
    obs = Column(Text, default="")
    estado = Column(String(30), default="Recebida")
    preco = Column(Float, default=0)
    data = Column(DateTime, default=datetime.datetime.utcnow)

class Sugestao(Base):
    __tablename__ = "sugestoes"
    id = Column(Integer, primary_key=True)
    cliente = Column(String(100), default="")
    telefone = Column(String(30), default="")
    tipo = Column(String(40), default="Sugestão")
    texto = Column(Text, default="")
    data = Column(DateTime, default=datetime.datetime.utcnow)

class Fluxo(Base):
    __tablename__ = "fluxo"
    id = Column(Integer, primary_key=True)
    quem = Column(String(100), default="")
    acao = Column(String(100), default="")
    detalhe = Column(Text, default="")
    data = Column(DateTime, default=datetime.datetime.utcnow)

# --- NOVO: MODELO DE ARQUIVO (para a IA ver ficheiros) ---
class Arquivo(Base):
    __tablename__ = "arquivos"
    id = Column(Integer, primary_key=True)
    nome = Column(String(200), nullable=False)
    tipo = Column(String(20), default="pdf")  # pdf, docx, txt, xlsx
    caminho = Column(String(500), nullable=False)
    conteudo_extraido = Column(Text, default="")  # texto extraído para a IA usar
    tamanho = Column(Integer, default=0)
    enviado_por = Column(String(100), default="Admin")
    data = Column(DateTime, default=datetime.datetime.utcnow)

Base.metadata.create_all(bind=engine)

# ============ FUNÇÕES ============
def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def hash_pw(p: str) -> str:
    return hashpw(p.encode(), hashpw(b"tongas-salt", hashpw(b"x", b"$2b$12$abcdefghijklmnopqrstuv"))).decode() if False else hashpw(p.encode(), __import__("bcrypt").gensalt()).decode()

def check_pw(p: str, h: str) -> bool:
    try: return checkpw(p.encode(), h.encode())
    except: return False

def criar_token(user: User):
    exp = datetime.datetime.utcnow() + datetime.timedelta(days=7)
    return jwt.encode({"sub": str(user.id), "exp": exp}, SECRET, algorithm=ALG)

def get_current(db: Session = Depends(get_db), request: Request = None):
    auth = request.headers.get("Authorization", "") if request else ""
    token = auth.replace("Bearer ", "") if auth.startswith("Bearer ") else None
    if not token:
        token = request.cookies.get("token") if request else None
    if not token:
        raise HTTPException(401, "Não autenticado")
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALG])
        uid = int(payload.get("sub"))
    except JWTError:
        raise HTTPException(401, "Token inválido")
    user = db.query(User).filter(User.id == uid).first()
    if not user or not user.active:
        raise HTTPException(401, "Conta inativa")
    return user

def require_admin(user: User = Depends(get_current)):
    if not user.is_admin:
        raise HTTPException(403, "Apenas Admin")
    return user

def log(db: Session, quem: str, acao: str, detalhe: str = ""):
    try:
        db.add(Fluxo(quem=quem, acao=acao, detalhe=detalhe))
        db.commit()
    except: db.rollback()

def foto_por_nome(nome: str) -> str:
    n = (nome or "").lower()
    base = "/static/imagem/"
    mapa = {
        "hamburguer": "hamburguer.jpg", "hambúrguer": "hamburguer.jpg",
        "sandes": "sandes.jpg", "sandwich": "sandes.jpg",
        "pizza": "pizza.jpg", "sumo": "sumo.jpg", "suco": "sumo.jpg",
        "bolo": "bolo.jpg", "frango": "frango.jpg", "batata": "batata.jpg",
        "fries": "batata.jpg", "refrigerante": "sumo.jpg", "cachorro": "cachorro.jpg",
        "tosta": "tosta.jpg", "prego": "prego.jpg", "churrasco": "churrasco.jpg",
        "logo": "logo.jpg"
    }
    for k, v in mapa.items():
        if k in n: return base + v
    return base + "logo.jpg"

def wpp_link(msg: str) -> str:
    from urllib.parse import quote
    return f"https://wa.me/{WPP_NUMERO}?text={quote(msg)}"

def seed(db: Session):
    if db.query(User).count() == 0:
        admin = User(nome=ADMIN_NOME, telefone=ADMIN_TELEFONE, idade=30, email=ADMIN_EMAIL, foto="", pais="Moçambique", bairro="Matola", endereco="Matola", tipo="Funcionário", password_hash=hash_pw(ADMIN_SENHA), pontos=0, active=True, is_admin=True)
        db.add(admin); db.commit()
    if db.query(Product).count() == 0:
        prods = [
            ("Hamburguer", "Lanches", 250, 120, 20, "Hamburguer artesanal com queijo"),
            ("Sandes", "Lanches", 180, 90, 15, "Sandes fresca"),
            ("Pizza", "Lanches", 400, 200, 8, "Pizza caseira"),
            ("Sumo", "Bebidas", 100, 40, 30, "Sumo natural"),
            ("Bolo de Aniversário", "Doces", 1500, 700, 3, "Bolo personalizado"),
            ("Frango Grelhado", "Pratos", 350, 180, 10, "Frango grelhado com molho"),
        ]
        for nome, cat, preco, custo, stock, desc in prods:
            db.add(Product(nome=nome, categoria=cat, preco=preco, custo=custo, stock=stock, foto=foto_por_nome(nome), descricao=desc))
        db.commit()
    if db.query(Fornecedor).count() == 0:
        db.add(Fornecedor(nome="Mercado Central", telefone="840000001", produto="Pão", preco=20, localizacao="Matola"))
        db.commit()

# --- NOVO: FUNÇÃO PARA EXTRAIR TEXTO DE FICHEIROS ---
def extrair_texto(caminho: str, tipo: str) -> str:
    try:
        if tipo == "pdf" and fitz:
            doc = fitz.open(caminho)
            texto = ""
            for page in doc:
                texto += page.get_text() + "\n"
            return texto[:20000]  # limite
        elif tipo == "docx" and Document:
            doc = Document(caminho)
            return "\n".join([p.text for p in doc.paragraphs])[:20000]
        elif tipo == "xlsx":
            df = pd.read_excel(caminho)
            return df.to_string()[:20000]
        elif tipo in ("txt", "csv"):
            with open(caminho, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()[:20000]
        return ""
    except Exception as e:
        return f"Erro ao ler ficheiro: {e}"

# ============ MODELOS PYDANTIC ============
class LoginIn(BaseModel): telefone: str; password: str
class RegisterIn(BaseModel):
    nome: str; telefone: str; idade: int = 18; email: str = ""; foto: str = ""; pais: str = "Moçambique"; bairro: str = ""; endereco: str = ""; tipo: str = "Cliente"; password: str
class MeUpdate(BaseModel):
    nome: Optional[str] = None; bairro: Optional[str] = None; endereco: Optional[str] = None; email: Optional[str] = None; foto: Optional[str] = None
class SenhaIn(BaseModel): antiga: str; nova: str
class ProdutoIn(BaseModel):
    nome: str; categoria: str = "Lanches"; preco: float = 0; custo: float = 0; stock: int = 0; stock_minimo: int = 5; foto: Optional[str] = None; descricao: str = ""
class FornIn(BaseModel): nome: str; telefone: str = ""; produto: str = ""; preco: float = 0; localizacao: str = ""
class CompraIn(BaseModel): fornecedor_id: int; produto: str; qtd: int = 1; preco_unitario: float = 0; pagamento: str = "Dinheiro"
class VendaIn(BaseModel): produto_id: int; qtd: int = 1; cliente: str = "Cliente Balcão"; cliente_tel: str = ""; pagamento: str = "M-Pesa"; data_pagamento: str = ""
class ProducaoIn(BaseModel): produto_id: int; qtd: int = 1; obs: str = ""
class DespesaIn(BaseModel): descricao: str; valor: float = 0; categoria: str = "Geral"
class EncIn(BaseModel):
    cliente: str = ""; telefone: str = ""; tipo: str; personalizacao: str = ""; data_entrega: str; hora_entrega: str = ""; modo: str = "Levantamento"; sinal: str = "Ainda não paguei"; obs: str = ""
class SugIn(BaseModel): texto: str; tipo: str = "Sugestão"
# --- NOVO ---
class ChatIn(BaseModel): mensagem: str

# ============ ROTAS BÁSICAS ============
@app.on_event("startup")
def startup():
    db = SessionLocal()
    try: seed(db)
    finally: db.close()

@app.get("/", response_class=HTMLResponse)
def home():
    with open(os.path.join(BASE_DIR, "static", "index.html"), encoding="utf-8") as f:
        return f.read()

@app.get("/health")
def health(): return {"ok": True, "app": "TONGAS BBQ V3"}

@app.post("/api/register")
def register(d: RegisterIn, db: Session = Depends(get_db)):
    tel = re.sub(r"\D", "", d.telefone)
    if len(tel) < 9: raise HTTPException(400, "Telefone inválido")
    if db.query(User).filter(User.telefone == tel).first(): raise HTTPException(400, "Telefone já registado")
    if len(d.password) < 4: raise HTTPException(400, "Senha curta, mínimo 4")
    u = User(nome=d.nome.strip(), telefone=tel, idade=d.idade, email=d.email, foto=d.foto or "", pais=d.pais, bairro=d.bairro, endereco=d.endereco, tipo=d.tipo if d.tipo in ("Cliente","Funcionário") else "Cliente", password_hash=hash_pw(d.password), pontos=0, active=True, is_admin=False)
    db.add(u); db.commit(); db.refresh(u)
    log(db, u.nome, "REGISTO", f"Nova conta {u.tipo}")
    return {"token": criar_token(u), "user": {"id": u.id, "nome": u.nome, "tipo": u.tipo, "is_admin": u.is_admin}}

@app.post("/api/login")
def login(d: LoginIn, db: Session = Depends(get_db)):
    tel = re.sub(r"\D", "", d.telefone)
    u = db.query(User).filter(User.telefone == tel).first()
    if not u or not check_pw(d.password, u.password_hash): raise HTTPException(401, "Telefone ou senha errada")
    if not u.active: raise HTTPException(403, "Conta demitida. Fala com o Admin.")
    log(db, u.nome, "LOGIN", "Entrou no sistema")
    return {"token": criar_token(u), "user": {"id": u.id, "nome": u.nome, "tipo": u.tipo, "is_admin": u.is_admin}}

@app.get("/api/me")
def me(user: User = Depends(get_current)):
    return {"id": user.id, "nome": user.nome, "telefone": user.telefone, "idade": user.idade, "email": user.email, "foto": user.foto, "bairro": user.bairro, "endereco": user.endereco, "tipo": user.tipo, "pontos": user.pontos, "is_admin": user.is_admin}

@app.put("/api/me")
def me_update(d: MeUpdate, user: User = Depends(get_current), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user.id).first()
    if d.nome: u.nome = d.nome
    if d.bairro is not None: u.bairro = d.bairro
    if d.endereco is not None: u.endereco = d.endereco
    if d.email is not None: u.email = d.email
    if d.foto: u.foto = d.foto
    db.commit(); log(db, u.nome, "PERFIL", "Atualizou perfil"); return {"ok": True}

@app.post("/api/me/senha")
def trocar_senha(d: SenhaIn, user: User = Depends(get_current), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user.id).first()
    if not check_pw(d.antiga, u.password_hash): raise HTTPException(400, "Senha antiga errada")
    if len(d.nova) < 4: raise HTTPException(400, "Nova senha curta")
    u.password_hash = hash_pw(d.nova); db.commit(); return {"ok": True}

# ============ PRODUTOS ============
@app.get("/api/products")
def listar_produtos(q: str = "", db: Session = Depends(get_db)):
    query = db.query(Product).filter(Product.ativo == True)
    if q: query = query.filter(Product.nome.ilike(f"%{q}%"))
    out = []
    for p in query.order_by(Product.nome).all():
        nome_exibir = p.nome
        # Se for Bolo, mostrar como Sumo (truque para não quebrar fotos)
        if "bolo" in p.nome.lower():
            nome_exibir = "Sumo"
        out.append({"id": p.id, "nome": nome_exibir, "nome_real": p.nome, "categoria": p.categoria, "preco": p.preco, "custo": p.custo, "stock": p.stock, "stock_minimo": p.stock_minimo, "foto": p.foto or foto_por_nome(p.nome), "descricao": p.descricao})
    return out

@app.post("/api/products")
def criar_produto(d: ProdutoIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    p = Product(nome=d.nome, categoria=d.categoria, preco=d.preco, custo=d.custo, stock=d.stock, stock_minimo=d.stock_minimo, foto=d.foto or foto_por_nome(d.nome), descricao=d.descricao)
    db.add(p); db.commit(); db.refresh(p); log(db, admin.nome, "PRODUTO", f"Criou {d.nome}"); return {"ok": True, "id": p.id}

@app.put("/api/products/{pid}")
def editar_produto(pid: int, d: ProdutoIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == pid).first()
    if not p: raise HTTPException(404, "Produto não encontrado")
    p.nome=d.nome; p.categoria=d.categoria; p.preco=d.preco; p.custo=d.custo; p.stock=d.stock; p.stock_minimo=d.stock_minimo; p.descricao=d.descricao
    if d.foto: p.foto=d.foto
    db.commit(); log(db, admin.nome, "PRODUTO", f"Editou {d.nome}"); return {"ok": True}

@app.delete("/api/products/{pid}")
def apagar_produto(pid: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == pid).first()
    if not p: raise HTTPException(404, "Não encontrado")
    p.ativo=False; db.commit(); log(db, admin.nome, "PRODUTO", f"Apagou {p.nome}"); return {"ok": True}

# ============ VENDAS / DASHBOARD ============
@app.get("/api/dashboard")
def dashboard(user: User = Depends(get_current), db: Session = Depends(get_db)):
    hoje = datetime.datetime.utcnow()
    inicio = hoje - datetime.timedelta(days=7)
    vendas = db.query(Venda).filter(Venda.data >= inicio).all()
    total_vendas = sum(v.total for v in vendas)
    total_lucro = sum(v.lucro for v in vendas)
    grafico = []
    for i in range(7):
        dia = (hoje - datetime.timedelta(days=6-i)).date()
        tot = sum(v.total for v in vendas if v.data.date() == dia)
        grafico.append({"label": dia.strftime("%a"), "vendas": tot})
    mais = db.query(Venda.produto, func.sum(Venda.qtd).label("qtd")).filter(Venda.data >= inicio).group_by(Venda.produto).order_by(func.sum(Venda.qtd).desc()).limit(5).all()
    return {"semana": {"vendas": total_vendas, "lucro": total_lucro}, "totais": {"clientes": db.query(User).filter(User.tipo=="Cliente").count(), "dividas": db.query(func.sum(Venda.total)).filter(Venda.estado=="Fiado").scalar() or 0}, "grafico": grafico, "mais_vendidos": [{"produto": m[0], "qtd": int(m[1])} for m in mais]}

@app.post("/api/vendas")
def nova_venda(d: VendaIn, user: User = Depends(get_current), db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == d.produto_id, Product.ativo==True).first()
    if not p: raise HTTPException(404, "Produto não encontrado")
    if p.stock < d.qtd: raise HTTPException(400, f"Stock insuficiente. Só tem {p.stock}")
    total = p.preco * d.qtd; custo = p.custo * d.qtd; lucro = total - custo
    estado = "Fiado" if "Fiado" in d.pagamento or "Dívida" in d.pagamento else "Paga"
    v = Venda(produto_id=p.id, produto=p.nome, qtd=d.qtd, preco=p.preco, total=total, custo_total=custo, lucro=lucro, cliente=d.cliente, cliente_tel=d.cliente_tel, pagamento=d.pagamento, estado=estado, data_pagamento=d.data_pagamento)
    p.stock -= d.qtd
    # Pontos para cliente se registado
    cliente_user = db.query(User).filter(User.telefone == re.sub(r"\D","", d.cliente_tel)).first() if d.cliente_tel else None
    if cliente_user:
        cliente_user.pontos += int(total // 100)
    db.add(v); db.commit()
    log(db, user.nome, "VENDA", f"{d.qtd}x {p.nome} = {total} MT para {d.cliente}")
    link = wpp_link(f"Olá {d.cliente}, a tua compra na TONGAS BBQ: {d.qtd}x {p.nome} = {total} MT. Obrigado! 🔥")
    return {"ok": True, "total": total, "whatsapp_link": link}

@app.get("/api/meu-historico")
def historico(user: User = Depends(get_current), db: Session = Depends(get_db)):
    if user.is_admin or user.tipo == "Funcionário":
        vendas = db.query(Venda).order_by(Venda.data.desc()).limit(50).all()
    else:
        vendas = db.query(Venda).filter((Venda.cliente_tel == user.telefone) | (Venda.cliente == user.nome)).order_by(Venda.data.desc()).limit(50).all()
    return [{"data": v.data.strftime("%d/%m %H:%M"), "produto": v.produto, "qtd": v.qtd, "total": v.total, "pagamento": v.pagamento, "estado": v.estado} for v in vendas]

@app.get("/api/financeiro")
def financeiro(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    dividas = db.query(Venda).filter(Venda.estado=="Fiado").order_by(Venda.data.desc()).all()
    compras = db.query(Compra).order_by(Compra.data.desc()).limit(50).all()
    return {"dividas": [{"id": v.id, "cliente": v.cliente, "produto": v.produto, "total": v.total} for v in dividas], "compras": [{"fornecedor": c.fornecedor, "produto": c.produto, "qtd": c.qtd, "total": c.total} for c in compras]}

@app.post("/api/vendas/{vid}/pagar")
def pagar_divida(vid: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    v = db.query(Venda).filter(Venda.id==vid).first()
    if not v: raise HTTPException(404, "Não encontrada")
    v.estado="Paga"; db.commit(); log(db, admin.nome, "DÍVIDA", f"Marcou pago {v.cliente} {v.total}"); return {"ok": True}

# ============ PRODUÇÃO / DESPESAS / FORNECEDORES ============
@app.post("/api/producao")
def nova_producao(d: ProducaoIn, user: User = Depends(get_current), db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id==d.produto_id).first()
    if not p: raise HTTPException(404, "Produto não encontrado")
    p.stock += d.qtd
    db.add(Producao(produto_id=p.id, produto=p.nome, qtd=d.qtd, obs=d.obs)); db.commit()
    log(db, user.nome, "PRODUÇÃO", f"Produziu {d.qtd}x {p.nome}"); return {"ok": True}

@app.post("/api/despesas")
def nova_despesa(d: DespesaIn, user: User = Depends(get_current), db: Session = Depends(get_db)):
    db.add(Despesa(descricao=d.descricao, valor=d.valor, categoria=d.categoria)); db.commit()
    log(db, user.nome, "DESPESA", f"{d.descricao} = {d.valor}"); return {"ok": True}

@app.get("/api/fornecedores")
def listar_forn(user: User = Depends(get_current), db: Session = Depends(get_db)):
    return [{"id": f.id, "nome": f.nome, "telefone": f.telefone, "produto": f.produto, "preco": f.preco, "localizacao": f.localizacao} for f in db.query(Fornecedor).all()]

@app.post("/api/fornecedores")
def criar_forn(d: FornIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    db.add(Fornecedor(nome=d.nome, telefone=d.telefone, produto=d.produto, preco=d.preco, localizacao=d.localizacao)); db.commit(); return {"ok": True}

@app.post("/api/compras")
def nova_compra(d: CompraIn, user: User = Depends(get_current), db: Session = Depends(get_db)):
    f = db.query(Fornecedor).filter(Fornecedor.id==d.fornecedor_id).first()
    if not f: raise HTTPException(404, "Fornecedor não encontrado")
    total = d.qtd * d.preco_unitario
    db.add(Compra(fornecedor_id=f.id, fornecedor=f.nome, produto=d.produto, qtd=d.qtd, preco_unitario=d.preco_unitario, total=total, pagamento=d.pagamento)); db.commit()
    log(db, user.nome, "COMPRA", f"Comprou {d.qtd}x {d.produto} de {f.nome} = {total}"); return {"ok": True}

# ============ ENCOMENDAS ============
@app.get("/api/encomendas")
def listar_enc(user: User = Depends(get_current), db: Session = Depends(get_db)):
    if user.is_admin or user.tipo=="Funcionário":
        encs = db.query(Encomenda).order_by(Encomenda.data.desc()).all()
    else:
        encs = db.query(Encomenda).filter((Encomenda.telefone==user.telefone)|(Encomenda.cliente==user.nome)).order_by(Encomenda.data.desc()).all()
    out=[]
    for e in encs:
        out.append({"id": e.id, "cliente": e.cliente, "telefone": e.telefone, "tipo": e.tipo, "personalizacao": e.personalizacao, "data_entrega": e.data_entrega, "hora_entrega": e.hora_entrega, "modo": e.modo, "sinal": e.sinal, "obs": e.obs, "estado": e.estado, "preco": e.preco, "whatsapp_link": wpp_link(f"Olá {e.cliente}, a tua encomenda {e.tipo} está {e.estado}. TONGAS BBQ 🔥")})
    return out

@app.post("/api/encomendas")
def criar_enc(d: EncIn, user: User = Depends(get_current), db: Session = Depends(get_db)):
    # Preço base: tenta achar produto
    p = db.query(Product).filter(Product.nome.ilike(f"%{d.tipo}%")).first()
    preco = p.preco if p else 0
    # Se tipo for Bolo, usa preço do Sumo para não quebrar
    if "bolo" in d.tipo.lower():
        ps = db.query(Product).filter(Product.nome.ilike("%sumo%")).first()
        if ps: preco = ps.preco
    e = Encomenda(cliente=d.cliente or user.nome, telefone=d.telefone or user.telefone, tipo=d.tipo, personalizacao=d.personalizacao, data_entrega=d.data_entrega, hora_entrega=d.hora_entrega, modo=d.modo, sinal=d.sinal, obs=d.obs, estado="Recebida", preco=preco)
    db.add(e); db.commit()
    log(db, user.nome, "ENCOMENDA", f"Nova encomenda {d.tipo} para {d.data_entrega}")
    return {"ok": True, "msg": "Encomenda recebida! Vamos confirmar no WhatsApp."}

@app.post("/api/encomendas/{eid}/estado")
def mudar_estado(eid: int, estado: str = Query(...), user: User = Depends(get_current), db: Session = Depends(get_db)):
    e = db.query(Encomenda).filter(Encomenda.id==eid).first()
    if not e: raise HTTPException(404, "Não encontrada")
    e.estado = estado; db.commit(); log(db, user.nome, "ENCOMENDA", f"Mudou {e.tipo} para {estado}"); return {"ok": True}

@app.post("/api/encomendas/{eid}/cancelar")
def cancelar_enc(eid: int, user: User = Depends(get_current), db: Session = Depends(get_db)):
    e = db.query(Encomenda).filter(Encomenda.id==eid).first()
    if not e: raise HTTPException(404, "Não encontrada")
    if not (user.is_admin or e.telefone==user.telefone): raise HTTPException(403, "Sem permissão")
    e.estado="Cancelada"; db.commit(); return {"ok": True}

# ============ PESSOAS / SUGESTÕES / ADMIN ============
@app.get("/api/pessoas")
def pessoas(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return [{"id": u.id, "nome": u.nome, "telefone": u.telefone, "tipo": u.tipo, "pontos": u.pontos, "active": u.active} for u in db.query(User).order_by(User.nome).all()]

@app.post("/api/pessoas/{uid}/demitir")
def demitir(uid: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id==uid).first()
    if not u: raise HTTPException(404, "Não encontrado")
    if u.id == admin.id: raise HTTPException(400, "Não podes demitir-te")
    u.active=False; db.commit(); log(db, admin.nome, "PESSOA", f"Demitiu {u.nome}"); return {"ok": True}

@app.post("/api/pessoas/{uid}/reativar")
def reativar(uid: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id==uid).first()
    if not u: raise HTTPException(404, "Não encontrado")
    u.active=True; db.commit(); return {"ok": True}

@app.post("/api/sugestoes")
def criar_sug(d: SugIn, user: User = Depends(get_current), db: Session = Depends(get_db)):
    db.add(Sugestao(cliente=user.nome, telefone=user.telefone, tipo=d.tipo, texto=d.texto)); db.commit(); return {"ok": True}

@app.get("/api/sugestoes")
def listar_sug(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return [{"cliente": s.cliente, "tipo": s.tipo, "texto": s.texto, "data": s.data.strftime("%d/%m %H:%M")} for s in db.query(Sugestao).order_by(Sugestao.data.desc()).all()]

@app.get("/api/admin/painel")
def painel(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    total_vendas = db.query(func.sum(Venda.total)).scalar() or 0
    total_lucro = db.query(func.sum(Venda.lucro)).scalar() or 0
    total_compras = db.query(func.sum(Compra.total)).scalar() or 0
    total_despesas = db.query(func.sum(Despesa.valor)).scalar() or 0
    dividas = db.query(func.sum(Venda.total)).filter(Venda.estado=="Fiado").scalar() or 0
    ult_v = db.query(Venda).order_by(Venda.data.desc()).limit(10).all()
    ult_c = db.query(Compra).order_by(Compra.data.desc()).limit(10).all()
    logs = db.query(Fluxo).order_by(Fluxo.data.desc()).limit(30).all()
    return {"resumo": {"total_vendas": total_vendas, "lucro_liquido_final": total_lucro - total_compras - total_despesas, "dividas": dividas, "total_compras": total_compras, "total_despesas": total_despesas}, "ultimas_vendas": [{"data": v.data.strftime("%d/%m %H:%M"), "cliente": v.cliente, "produto": v.produto, "qtd": v.qtd, "total": v.total} for v in ult_v], "ultimas_compras": [{"data": c.data.strftime("%d/%m %H:%M"), "fornecedor": c.fornecedor, "produto": c.produto, "qtd": c.qtd, "total": c.total} for c in ult_c], "fluxo": [{"data": l.data.strftime("%d/%m %H:%M"), "quem": l.quem, "acao": l.acao, "detalhe": l.detalhe} for l in logs]}

@app.get("/api/backup")
def backup(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    data = {
        "users": [{"nome": u.nome, "telefone": u.telefone, "tipo": u.tipo} for u in db.query(User).all()],
        "products": [{"nome": p.nome, "preco": p.preco, "stock": p.stock} for p in db.query(Product).all()],
        "vendas": [{"produto": v.produto, "total": v.total, "data": str(v.data)} for v in db.query(Venda).all()],
    }
    return data

@app.get("/api/export/excel")
def export_excel(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = "Vendas"
    ws.append(["Data", "Cliente", "Produto", "Qtd", "Total", "Pagamento", "Estado"])
    for v in db.query(Venda).order_by(Venda.data.desc()).limit(500).all():
        ws.append([v.data.strftime("%d/%m/%Y %H:%M"), v.cliente, v.produto, v.qtd, v.total, v.pagamento, v.estado])
    ws2 = wb.create_sheet("Produtos")
    ws2.append(["Nome", "Preço", "Custo", "Stock"])
    for p in db.query(Product).all():
        ws2.append([p.nome, p.preco, p.custo, p.stock])
    buf = io.BytesIO(); wb.save(buf); buf.seek(0)
    return StreamingResponse(buf, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", headers={"Content-Disposition": "attachment; filename=tongas.xlsx"})

# ============ NOVO: UPLOAD + CHAT IA ============
@app.post("/api/upload")
async def upload_arquivo(file: UploadFile = File(...), admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    nome = file.filename or "ficheiro"
    ext = nome.split(".")[-1].lower() if "." in nome else "txt"
    if ext not in ("pdf", "docx", "txt", "csv", "xlsx"):
        raise HTTPException(400, "Só aceito PDF, Word, TXT, CSV, Excel")
    caminho = os.path.join(UPLOAD_DIR, f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{nome}")
    conteudo = await file.read()
    with open(caminho, "wb") as f:
        f.write(conteudo)
    texto = extrair_texto(caminho, ext if ext != "csv" else "txt")
    arq = Arquivo(nome=nome, tipo=ext, caminho=caminho, conteudo_extraido=texto, tamanho=len(conteudo), enviado_por=admin.nome)
    db.add(arq); db.commit()
    log(db, admin.nome, "UPLOAD", f"Enviou {nome} ({len(conteudo)} bytes)")
    return {"ok": True, "id": arq.id, "nome": nome, "texto_lido": len(texto)}

@app.get("/api/arquivos")
def listar_arquivos(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return [{"id": a.id, "nome": a.nome, "tipo": a.tipo, "tamanho": a.tamanho, "enviado_por": a.enviado_por, "data": a.data.strftime("%d/%m %H:%M")} for a in db.query(Arquivo).order_by(Arquivo.data.desc()).all()]

@app.post("/api/chat")
def chat_ia(d: ChatIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    msg = d.mensagem.lower()
    # Procura nos ficheiros enviados
    arquivos = db.query(Arquivo).all()
    contexto = ""
    for a in arquivos:
        if a.conteudo_extraido:
            # Se a mensagem tem palavras do ficheiro, inclui
            contexto += f"\n--- FICHEIRO {a.nome} ---\n{a.conteudo_extraido[:5000]}\n"
    # Respostas simples baseadas em dados
    if "venda" in msg or "vendeu" in msg or "total" in msg:
        total = db.query(func.sum(Venda.total)).scalar() or 0
        return {"resposta": f"Total de vendas até agora: {total} MT. Tens {db.query(Venda).count()} vendas registadas." + (f"\n\nDos teus ficheiros, encontrei:\n{contexto[:2000]}" if contexto else "")}
    if "stock" in msg or "estoque" in msg:
        prods = db.query(Product).filter(Product.stock <= 5).all()
        lista = ", ".join([f"{p.nome} ({p.stock})" for p in prods]) or "Nenhum produto com stock baixo"
        return {"resposta": f"Produtos com stock baixo: {lista}"}
    if "divida" in msg:
        div = db.query(func.sum(Venda.total)).filter(Venda.estado=="Fiado").scalar() or 0
        return {"resposta": f"Dívidas por receber: {div} MT"}
    if "ficheiro" in msg or "arquivo" in msg or "pdf" in msg:
        nomes = ", ".join([a.nome for a in arquivos]) or "Nenhum ficheiro enviado ainda"
        return {"resposta": f"Ficheiros que tens: {nomes}\n\nConteúdo que li:\n{contexto[:3000]}" if contexto else "Ainda não enviaste nenhum ficheiro. Usa o botão Upload."}
    if contexto:
        # Se há contexto, devolve um resumo
        return {"resposta": f"Baseado nos teus ficheiros, encontrei isto:\n{contexto[:3000]}\n\nPergunta-me sobre vendas, stock ou dívidas para mais detalhes."}
    return {"resposta": "Sou a IA da TONGAS. Pergunta-me sobre vendas, stock, dívidas ou envia um PDF/Excel para eu ler. Ex: 'Quanto vendi esta semana?' ou 'Que produtos estão com stock baixo?'"}

# ============ ERRO 404 BONITO ============
@app.exception_handler(404)
async def not_found(request: Request, exc):
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": "Não encontrado"}, status_code=404)
    return RedirectResponse(url="/")
