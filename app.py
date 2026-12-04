from fastapi import FastAPI, Request, Header
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import sqlite3, os, hashlib, csv, io
from datetime import datetime, timedelta

app = FastAPI()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "tongas.db")
os.makedirs(os.path.join(BASE_DIR, "static"), exist_ok=True)
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

SECRET = "tonga-segredo-123"

# ============ TONGAS BBQ - NUMERO DO DONO ============
ADMIN_WHATSAPP = "258870519570"

def conn_db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def hash_pw(p): return hashlib.sha256((str(p)+SECRET).encode()).hexdigest()
def make_token(uid): return f"{uid}.{hashlib.sha256((str(uid)+SECRET).encode()).hexdigest()[:20]}"
def get_user_from_token(auth: str = ""):
    if not auth or not auth.startswith("Bearer "): return None
    tok = auth[7:]
    try: uid = int(tok.split(".")[0])
    except: return None
    if make_token(uid) != tok: return None
    c = conn_db(); r = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone(); c.close()
    return dict(r) if r else None

def init_db():
    c = conn_db(); cur = c.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, telefone TEXT UNIQUE, idade INTEGER, email TEXT, foto TEXT, pais TEXT, bairro TEXT, endereco TEXT, tipo TEXT, password TEXT, pontos INTEGER DEFAULT 0, active INTEGER DEFAULT 1, is_admin INTEGER DEFAULT 0)")
    cur.execute("CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, categoria TEXT, preco REAL, custo REAL DEFAULT 0, stock INTEGER DEFAULT 0, stock_minimo INTEGER DEFAULT 5, foto TEXT, descricao TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS vendas (id INTEGER PRIMARY KEY AUTOINCREMENT, produto TEXT, produto_id INTEGER, qtd INTEGER DEFAULT 1, total REAL, cliente TEXT, cliente_tel TEXT, pagamento TEXT, data_pagamento TEXT, data TEXT, estado TEXT DEFAULT 'Pago', quem TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS encomendas (id INTEGER PRIMARY KEY AUTOINCREMENT, cliente TEXT, telefone TEXT, tipo TEXT, personalizacao TEXT, data_entrega TEXT, hora_entrega TEXT, modo TEXT, sinal TEXT, obs TEXT, estado TEXT DEFAULT 'Pendente', preco REAL DEFAULT 0, whatsapp_link TEXT, data TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS fornecedores (id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, telefone TEXT, produto TEXT, preco REAL, localizacao TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS compras (id INTEGER PRIMARY KEY AUTOINCREMENT, fornecedor TEXT, fornecedor_id INTEGER, produto TEXT, qtd INTEGER, total REAL, pagamento TEXT, data TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS despesas (id INTEGER PRIMARY KEY AUTOINCREMENT, descricao TEXT, valor REAL, categoria TEXT, data TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS producao (id INTEGER PRIMARY KEY AUTOINCREMENT, produto TEXT, produto_id INTEGER, qtd INTEGER, obs TEXT, data TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS sugestoes (id INTEGER PRIMARY KEY AUTOINCREMENT, cliente TEXT, tipo TEXT, texto TEXT, data TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY AUTOINCREMENT, quem TEXT, acao TEXT, detalhe TEXT, data TEXT)")
    if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]==0:
        cur.execute("INSERT INTO users (nome,telefone,idade,email,tipo,password,pontos,is_admin) VALUES (?,?,?,?,?,?,?,?)", ("Admin Tongas","900000000",30,"admin@tongas.co.mz","Admin",hash_pw("admin123"),0,1))
        cur.execute("INSERT INTO users (nome,telefone,idade,email,tipo,password,pontos) VALUES (?,?,?,?,?,?,?)", ("Felix","800000000",25,"felix@tongas.co.mz","Funcionário",hash_pw("1234"),0))
        cur.execute("INSERT INTO users (nome,telefone,idade,email,tipo,password,pontos) VALUES (?,?,?,?,?,?,?)", ("Cliente Teste","840000000",22,"cliente@tongas.co.mz","Cliente",hash_pw("1234"),10))
    if cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]==0:
        for p in [("Burger Classico","Burgers",150,80,20,"Burger com queijo",""),("Pizza Margherita","Pizzas",350,150,10,"Molho e queijo",""),("Sumo Natural","Bebidas",80,30,30,"Laranja natural","")]:
            cur.execute("INSERT INTO products (nome,categoria,preco,custo,stock,descricao,foto) VALUES (?,?,?,?,?,?,?)", p)
    c.commit(); c.close()
init_db()

def log(quem,acao,detalhe):
    c=conn_db(); c.execute("INSERT INTO logs (quem,acao,detalhe,data) VALUES (?,?,?,?)",(quem,acao,detalhe,datetime.now().strftime("%d/%m %H:%M"))); c.commit(); c.close()

@app.get("/", response_class=HTMLResponse)
async def home():
    for p in [os.path.join(BASE_DIR,"templates","index.html"), os.path.join(BASE_DIR,"index.html"), os.path.join(BASE_DIR,"static","index.html")]:
        if os.path.exists(p): return FileResponse(p)
    return HTMLResponse("<h1>TONGAS BBQ - falta templates/index.html</h1>")

# ============ LOGIN - ABAS: 1.CLIENTE / 2.FUNCIONARIO / 3.ADMIN ============
@app.post("/api/login")
async def login(req: Request):
    d=await req.json(); c=conn_db(); u=c.execute("SELECT * FROM users WHERE telefone=?",(str(d.get("telefone")),)).fetchone(); c.close()
    if not u or u["password"]!=hash_pw(d.get("password")): return JSONResponse({"detail":"Telefone ou senha incorreta"},status_code=401)
    if u["active"]==0: return JSONResponse({"detail":"Conta desativada"},status_code=403)
    tipo_aba = d.get("tipo_login", "Cliente")
    if u["tipo"] != tipo_aba:
        return JSONResponse({"detail":f"Esta conta é de {u['tipo']}. Entra na aba {u['tipo']}!"},status_code=403)
    return {"token":make_token(u["id"])}

# ============ REGISTO - SÓ CLIENTE CRIA CONTA ============
@app.post("/api/register")
async def register(req: Request):
    d=await req.json(); c=conn_db()
    try:
        c.execute("INSERT INTO users (nome,telefone,idade,email,foto,pais,bairro,endereco,tipo,password,pontos,is_admin) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",(d.get("nome"),str(d.get("telefone")),int(d.get("idade") or 18),d.get("email",""),d.get("foto",""),d.get("pais","Moçambique"),d.get("bairro",""),d.get("endereco",""),"Cliente",hash_pw(d.get("password")),0,0))
        c.commit(); uid=c.execute("SELECT id FROM users WHERE telefone=?",(str(d.get("telefone")),)).fetchone()[0]
    except Exception as e:
        c.close(); return JSONResponse({"detail":"Telefone já existe"},status_code=400)
    c.close(); return {"token":make_token(uid)}

@app.get("/api/me")
async def me(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    u.pop("password",None); return u

@app.put("/api/me")
async def me_put(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    d=await req.json(); c=conn_db()
    c.execute("UPDATE users SET nome=?, bairro=?, endereco=?, email=?, foto=COALESCE(NULLIF(?,''),foto) WHERE id=?",(d.get("nome",u["nome"]),d.get("bairro",u["bairro"]),d.get("endereco",u["endereco"]),d.get("email",u["email"]),d.get("foto",""),u["id"])); c.commit(); c.close(); return {"ok":True}

@app.post("/api/me/senha")
async def me_senha(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    d=await req.json()
    if hash_pw(d.get("antiga"))!=u["password"]: return JSONResponse({"detail":"Senha antiga errada"},status_code=400)
    c=conn_db(); c.execute("UPDATE users SET password=? WHERE id=?",(hash_pw(d.get("nova")),u["id"])); c.commit(); c.close(); return {"ok":True}

@app.get("/api/products")
async def get_prods(authorization: str = Header("")):
    c=conn_db(); r=[dict(x) for x in c.execute("SELECT * FROM products ORDER BY id DESC")]; c.close(); return r

@app.post("/api/products")
async def add_prod(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]: return JSONResponse({"detail":"Só Admin"},status_code=403)
    d=await req.json(); c=conn_db(); c.execute("INSERT INTO products (nome,categoria,preco,custo,stock,stock_minimo,foto,descricao) VALUES (?,?,?,?,?,?,?,?)",(d.get("nome"),d.get("categoria"),float(d.get("preco") or 0),float(d.get("custo") or 0),int(d.get("stock") or 0),5,d.get("foto",""),d.get("descricao",""))); c.commit(); c.close(); log(u["nome"],"Adicionou produto",d.get("nome","")); return {"ok":True}

@app.put("/api/products/{pid}")
async def upd_prod(pid:int, req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]: return JSONResponse({"detail":"Só Admin"},status_code=403)
    d=await req.json(); c=conn_db(); c.execute("UPDATE products SET nome=?,categoria=?,preco=?,custo=?,stock=?,foto=COALESCE(NULLIF(?,''),foto),descricao=? WHERE id=?",(d.get("nome"),d.get("categoria"),float(d.get("preco") or 0),float(d.get("custo") or 0),int(d.get("stock") or 0),d.get("foto",""),d.get("descricao",""),pid)); c.commit(); c.close(); return {"ok":True}

@app.delete("/api/products/{pid}")
async def del_prod(pid:int, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]: return JSONResponse({"detail":"Só Admin"},status_code=403)
    c=conn_db(); c.execute("DELETE FROM products WHERE id=?",(pid,)); c.commit(); c.close(); return {"ok":True}

@app.get("/api/dashboard")
async def dash(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    c=conn_db(); vendas=c.execute("SELECT COALESCE(SUM(total),0) FROM vendas").fetchone()[0]; lucro=vendas - c.execute("SELECT COALESCE(SUM(total),0) FROM compras").fetchone()[0] - c.execute("SELECT COALESCE(SUM(valor),0) FROM despesas").fetchone()[0]; clientes=c.execute("SELECT COUNT(*) FROM users WHERE tipo='Cliente'").fetchone()[0]; dividas=c.execute("SELECT COALESCE(SUM(total),0) FROM vendas WHERE estado='Dívida'").fetchone()[0]; mv=[dict(x) for x in c.execute("SELECT produto, SUM(qtd) as qtd FROM vendas GROUP BY produto ORDER BY qtd DESC LIMIT 5")]; c.close()
    graf=[{"label":(datetime.now()-timedelta(days=6-i)).strftime("%a"),"vendas":0} for i in range(7)]
    return {"semana":{"vendas":vendas,"lucro":lucro},"totais":{"clientes":clientes,"dividas":dividas},"grafico":graf,"mais_vendidos":mv}

# ============ VENDAS - MENSAGEM VAI PARA O TEU NUMERO 870519570 ============
@app.post("/api/vendas")
async def venda(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    d=await req.json(); c=conn_db(); p=c.execute("SELECT * FROM products WHERE id=?",(int(d.get("produto_id")),)).fetchone()
    if not p: c.close(); return JSONResponse({"detail":"Produto não encontrado"},status_code=404)
    qtd=int(d.get("qtd") or 1); total=p["preco"]*qtd; estado="Dívida" if d.get("pagamento")=="Dívida" else "Pago"
    c.execute("INSERT INTO vendas (produto,produto_id,qtd,total,cliente,cliente_tel,pagamento,data_pagamento,data,estado,quem) VALUES (?,?,?,?,?,?,?,?,?,?,?)",(p["nome"],p["id"],qtd,total,d.get("cliente","Cliente Balcão"),d.get("cliente_tel",""),d.get("pagamento","Dinheiro"),d.get("data_pagamento",""),datetime.now().strftime("%d/%m %H:%M"),estado,u["nome"]))
    c.execute("UPDATE products SET stock=stock-? WHERE id=?",(qtd,p["id"]))
    vid=c.execute("SELECT MAX(id) FROM vendas").fetchone()[0]; c.commit(); c.close(); log(u["nome"],"Venda",f"{p['nome']} x{qtd} = {total} MT")
    link_admin = f"https://wa.me/{ADMIN_WHATSAPP}?text=NOVA VENDA - TONGAS BBQ: {p['nome']} x{qtd} = {total} MT - Cliente: {d.get('cliente')} ({d.get('cliente_tel')}) Pagamento: {d.get('pagamento')}"
    return {"total":total,"whatsapp_link":link_admin,"id":vid}

@app.post("/api/vendas/{vid}/pagar")
async def pagar(vid:int, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]: return JSONResponse({"detail":"Só Admin"},status_code=403)
    c=conn_db(); c.execute("UPDATE vendas SET estado='Pago' WHERE id=?",(vid,)); c.commit(); c.close(); return {"ok":True}

@app.get("/api/encomendas")
async def get_enc(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    c=conn_db()
    if u["tipo"]=="Cliente": r=[dict(x) for x in c.execute("SELECT * FROM encomendas WHERE telefone=? ORDER BY id DESC",(u["telefone"],))]
    else: r=[dict(x) for x in c.execute("SELECT * FROM encomendas ORDER BY id DESC")]
    c.close(); return r

# ============ ENCOMENDAS - MENSAGEM VAI PARA O TEU NUMERO 870519570 ============
@app.post("/api/encomendas")
async def add_enc(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    d=await req.json(); c=conn_db()
    msg = f"🔥 NOVA ENCOMENDA - TONGAS BBQ%0A%0A👤 Cliente: {u['nome']}%0A📞 Tel: {u['telefone']}%0A🍔 Pedido: {d.get('tipo')}%0A📝 Personalização: {d.get('personalizacao','')}%0A📅 Entrega: {d.get('data_entrega')} às {d.get('hora_entrega')}%0A🚚 Modo: {d.get('modo')}%0A💰 Sinal: {d.get('sinal')}%0A📋 Obs: {d.get('obs','')}"
    link_admin = f"https://wa.me/{ADMIN_WHATSAPP}?text={msg}"
    c.execute("INSERT INTO encomendas (cliente,telefone,tipo,personalizacao,data_entrega,hora_entrega,modo,sinal,obs,estado,preco,whatsapp_link,data) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",(d.get("cliente",u["nome"]),u["telefone"],d.get("tipo"),d.get("personalizacao",""),d.get("data_entrega"),d.get("hora_entrega"),d.get("modo"),d.get("sinal"),d.get("obs",""),"Pendente",150,link_admin,datetime.now().strftime("%d/%m"))); c.commit(); c.close(); return {"msg":"Encomenda recebida!", "whatsapp_link": link_admin}

@app.post("/api/encomendas/{eid}/estado")
async def enc_estado(eid:int, req: Request, estado: str = "", authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    c=conn_db(); c.execute("UPDATE encomendas SET estado=? WHERE id=?",(estado,eid)); c.commit(); c.close(); return {"ok":True}

@app.post("/api/encomendas/{eid}/cancelar")
async def enc_cancel(eid:int, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    c=conn_db(); c.execute("UPDATE encomendas SET estado='Cancelada' WHERE id=?",(eid,)); c.commit(); c.close(); return {"ok":True}

@app.get("/api/meu-historico")
async def hist(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    c=conn_db(); r=[dict(x) for x in c.execute("SELECT data, produto, qtd, total, pagamento, estado FROM vendas WHERE cliente_tel=? ORDER BY id DESC",(u["telefone"],))]; c.close(); return r

@app.get("/api/pessoas")
async def pessoas(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]: return JSONResponse({"detail":"Só Admin"},status_code=403)
    c=conn_db(); r=[dict(x) for x in c.execute("SELECT id,nome,telefone,tipo,pontos,active FROM users ORDER BY id")]; c.close(); return r

# ============ ADMIN CRIA FUNCIONÁRIO - SÓ ADMIN ============
@app.post("/api/pessoas")
async def criar_pessoa(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]:
        return JSONResponse({"detail":"Só Admin"}, status_code=403)
    d=await req.json(); c=conn_db()
    try:
        tipo_novo = d.get("tipo", "Funcionário")
        if tipo_novo != "Funcionário":
            c.close()
            return JSONResponse({"detail":"Admin só pode criar Funcionário"}, status_code=400)
        c.execute("INSERT INTO users (nome,telefone,idade,email,tipo,password,pontos,is_admin) VALUES (?,?,?,?,?,?,?,?)",
            (d.get("nome"), str(d.get("telefone")), int(d.get("idade") or 18), d.get("email",""), tipo_novo, hash_pw(d.get("password")), 0, 0))
        c.commit()
    except Exception as e:
        c.close(); return JSONResponse({"detail":"Telefone já existe!"}, status_code=400)
    c.close(); log(u["nome"], "Criou Funcionário", d.get("nome",""))
    return {"ok":True, "msg":"Funcionário criado com sucesso!"}

@app.post("/api/pessoas/{pid}/demitir")
async def demitir(pid:int, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]: return JSONResponse({"detail":"Só Admin"},status_code=403)
    c=conn_db(); c.execute("UPDATE users SET active=0 WHERE id=?",(pid,)); c.commit(); c.close(); return {"ok":True}

@app.post("/api/pessoas/{pid}/reativar")
async def reativar(pid:int, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]: return JSONResponse({"detail":"Só Admin"},status_code=403)
    c=conn_db(); c.execute("UPDATE users SET active=1 WHERE id=?",(pid,)); c.commit(); c.close(); return {"ok":True}

@app.get("/api/financeiro")
async def fin(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]: return JSONResponse({"detail":"Só Admin"},status_code=403)
    c=conn_db(); div=[dict(x) for x in c.execute("SELECT id,cliente,produto,total FROM vendas WHERE estado='Dívida'")]; comp=[dict(x) for x in c.execute("SELECT fornecedor,produto,qtd,total FROM compras ORDER BY id DESC LIMIT 20")]; c.close(); return {"dividas":div,"compras":comp}

@app.get("/api/sugestoes")
async def get_sug(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    c=conn_db(); r=[dict(x) for x in c.execute("SELECT * FROM sugestoes ORDER BY id DESC")]; c.close(); return r

@app.post("/api/sugestoes")
async def add_sug(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    d=await req.json(); c=conn_db(); c.execute("INSERT INTO sugestoes (cliente,tipo,texto,data) VALUES (?,?,?,?)",(u["nome"],d.get("tipo"),d.get("texto"),datetime.now().strftime("%d/%m"))); c.commit(); c.close(); return {"ok":True}

@app.get("/api/fornecedores")
async def get_forn(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    c=conn_db(); r=[dict(x) for x in c.execute("SELECT * FROM fornecedores ORDER BY id DESC")]; c.close(); return r

@app.post("/api/fornecedores")
async def add_forn(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    d=await req.json(); c=conn_db(); c.execute("INSERT INTO fornecedores (nome,telefone,produto,preco,localizacao) VALUES (?,?,?,?,?)",(d.get("nome"),d.get("telefone"),d.get("produto"),float(d.get("preco") or 0),d.get("localizacao",""))); c.commit(); c.close(); return {"ok":True}

@app.post("/api/despesas")
async def add_desp(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    d=await req.json(); c=conn_db(); c.execute("INSERT INTO despesas (descricao,valor,categoria,data) VALUES (?,?,?,?)",(d.get("descricao"),float(d.get("valor") or 0),d.get("categoria"),datetime.now().strftime("%d/%m"))); c.commit(); c.close(); return {"ok":True}

@app.post("/api/producao")
async def add_prod2(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    d=await req.json(); c=conn_db(); p=c.execute("SELECT * FROM products WHERE id=?",(int(d.get("produto_id") or 0),)).fetchone()
    if p: c.execute("INSERT INTO producao (produto,produto_id,qtd,obs,data) VALUES (?,?,?,?,?)",(p["nome"],p["id"],int(d.get("qtd") or 1),d.get("obs",""),datetime.now().strftime("%d/%m"))); c.execute("UPDATE products SET stock=stock+? WHERE id=?",(int(d.get("qtd") or 1),p["id"]))
    c.commit(); c.close(); return {"ok":True}

@app.post("/api/compras")
async def add_compra(req: Request, authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    d=await req.json(); c=conn_db(); f=c.execute("SELECT * FROM fornecedores WHERE id=?",(int(d.get("fornecedor_id") or 0),)).fetchone(); fname=f["nome"] if f else "Fornecedor"
    total=float(d.get("preco_unitario") or 0)*int(d.get("qtd") or 1); c.execute("INSERT INTO compras (fornecedor,fornecedor_id,produto,qtd,total,pagamento,data) VALUES (?,?,?,?,?,?,?)",(fname,int(d.get("fornecedor_id") or 0),d.get("produto"),int(d.get("qtd") or 1),total,d.get("pagamento"),datetime.now().strftime("%d/%m"))); c.commit(); c.close(); return {"ok":True}

@app.get("/api/admin/painel")
async def painel(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u or not u["is_admin"]: return JSONResponse({"detail":"Só Admin"},status_code=403)
    c=conn_db(); tv=c.execute("SELECT COALESCE(SUM(total),0) FROM vendas").fetchone()[0]; tc=c.execute("SELECT COALESCE(SUM(total),0) FROM compras").fetchone()[0]; td=c.execute("SELECT COALESCE(SUM(valor),0) FROM despesas").fetchone()[0]; div=c.execute("SELECT COALESCE(SUM(total),0) FROM vendas WHERE estado='Dívida'").fetchone()[0]; uv=[dict(x) for x in c.execute("SELECT data,cliente,produto,qtd,total FROM vendas ORDER BY id DESC LIMIT 10")]; uc=[dict(x) for x in c.execute("SELECT data,fornecedor,produto,qtd,total FROM compras ORDER BY id DESC LIMIT 10")]; fl=[dict(x) for x in c.execute("SELECT data,quem,acao,detalhe FROM logs ORDER BY id DESC LIMIT 20")]; c.close()
    return {"resumo":{"total_vendas":tv,"lucro_liquido_final":tv-tc-td,"dividas":div},"ultimas_vendas":uv,"ultimas_compras":uc,"fluxo":fl}

@app.get("/api/backup")
async def backup(authorization: str = Header("")):
    u=get_user_from_token(authorization)
    if not u: return JSONResponse({"detail":"Não autorizado"},status_code=401)
    c=conn_db(); data={t:[dict(x) for x in c.execute(f"SELECT * FROM {t}")] for t in ["users","products","vendas","encomendas"]}; c.close(); return data

@app.get("/api/export/excel")
async def export_excel():
    c=conn_db(); rows=[dict(x) for x in c.execute("SELECT data,cliente,produto,qtd,total,pagamento,estado FROM vendas")]; c.close()
    out=io.StringIO(); w=csv.writer(out); w.writerow(["data","cliente","produto","qtd","total","pagamento","estado"])
    for r in rows: w.writerow([r["data"],r["cliente"],r["produto"],r["qtd"],r["total"],r["pagamento"],r["estado"]])
    return HTMLResponse(out.getvalue(), media_type="text/csv", headers={"Content-Disposition":"attachment; filename=tongas.csv"})
