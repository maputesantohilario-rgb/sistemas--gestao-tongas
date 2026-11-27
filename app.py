import os, sqlite3, secrets
from flask import Flask, render_template, request, redirect, session, g
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "tonga123")
ADMIN_USER = "admin"
ADMIN_PASS = "tonga123"
DB = "tongas.db"
UPLOAD = "static/uploads"
os.makedirs(UPLOAD, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD

def db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close(e):
    d = g.pop('db', None)
    if d: d.close()

def validar_numero(telefone):
    telefone = str(telefone).strip()
    if len(telefone) != 9 or not telefone.isdigit() or not telefone.startswith("8"):
        return False
    return True

def init():
    con = db()
    con.execute("CREATE TABLE IF NOT EXISTS produtos (id INTEGER PRIMARY KEY, nome TEXT, categoria TEXT, preco REAL, descricao TEXT, foto TEXT)")
    con.execute("CREATE TABLE IF NOT EXISTS vendas (id INTEGER PRIMARY KEY, produto TEXT, preco REAL, quem TEXT, data TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    con.execute("CREATE TABLE IF NOT EXISTS clientes (id INTEGER PRIMARY KEY, nome TEXT, telefone TEXT UNIQUE, senha TEXT, foto TEXT DEFAULT 'foto_perfil.png')")
    con.execute("CREATE TABLE IF NOT EXISTS trabalhadores (id INTEGER PRIMARY KEY, nome TEXT, user TEXT UNIQUE, telefone TEXT UNIQUE, codigo TEXT, foto TEXT DEFAULT 'foto_perfil.png')")
    if con.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]==0:
        dados=[("Burger Tongas Gigante","Burgers",750,"Pão, carne, queijo","foto1.jpg"),("Mini Burgers (4)","Burgers",500,"4 mini burgers","foto2.jpg"),("Burger Simples","Burgers",350,"Pão, carne","foto3.jpg"),("Tosta Mista","Tostas",250,"Queijo e fiambre","foto4.jpg"),("Pizza Frango","Pizzas",800,"Frango, queijo","foto5.jpg"),("Wrap Frango","Wraps",400,"Frango grelhado","foto6.jpg"),("Sumo Natural","Bebidas",150,"Laranja","foto7.jpg"),("Milkshake","Bebidas",300,"Chocolate","foto8.jpg")]
        con.executemany("INSERT INTO produtos (nome,categoria,preco,descricao,foto) VALUES (?,?,?,?,?)", dados)
    if con.execute("SELECT COUNT(*) FROM trabalhadores").fetchone()[0]==0:
        con.execute("INSERT INTO trabalhadores (nome,user,telefone,codigo,foto) VALUES ('Santò','santo','840000001','1234','foto_perfil.png')")
        con.execute("INSERT INTO trabalhadores (nome,user,telefone,codigo,foto) VALUES ('Paquito','paquito','840000002','1234','foto_perfil.png')")
    con.commit()

with app.app_context(): init()

def salvar_foto(file):
    if file and file.filename!="":
        nome = secure_filename(file.filename)
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], nome))
        return f"uploads/{nome}"
    return None

@app.route("/")
def index():
    if session.get("tipo")=="dono": return redirect("/admin")
    if session.get("tipo")=="trab": return redirect("/trabalhador")
    if session.get("tipo")=="cliente": return redirect("/cliente")
    return render_template("tudo.html", pagina="login")

@app.route("/criar_conta_cliente", methods=["POST"])
def criar_cliente():
    nome=request.form.get("nome"); telefone=request.form.get("telefone").strip(); senha=request.form.get("senha")
    if not validar_numero(telefone):
        return "❌ O número tem de ter EXATAMENTE 9 números e começar com 8. Ex: 840000000 <a href='/'>Voltar</a>"
    con=db()
    existe=con.execute("SELECT * FROM clientes WHERE telefone=?",(telefone,)).fetchone()
    if existe:
        return "❌ Este número já tem conta! Faz ENTRAR. <a href='/'>Voltar</a>"
    foto = salvar_foto(request.files.get("foto")) or "foto_perfil.png"
    con.execute("INSERT INTO clientes (nome,telefone,senha,foto) VALUES (?,?,?,?)",(nome,telefone,senha,foto)); con.commit()
    session["tipo"]="cliente"; session["user"]=nome; session["telefone"]=telefone
    return redirect("/cliente")

@app.route("/entrar_cliente", methods=["POST"])
def entrar_cliente():
    c=db().execute("SELECT * FROM clientes WHERE telefone=? AND senha=?",(request.form.get("telefone"),request.form.get("senha"))).fetchone()
    if not c: return "Telefone ou senha errada! <a href='/'>Voltar</a>"
    session["tipo"]="cliente"; session["user"]=c["nome"]; session["telefone"]=c["telefone"]
    return redirect("/cliente")

@app.route("/criar_conta_funcionario", methods=["POST"])
def criar_func():
    nome=request.form.get("nome"); user=request.form.get("user"); telefone=request.form.get("telefone").strip(); senha=request.form.get("senha")
    if not validar_numero(telefone):
        return "❌ Número do Funcionário tem de ter 9 números! <a href='/'>Voltar</a>"
    con=db()
    existe=con.execute("SELECT * FROM trabalhadores WHERE user=? OR telefone=?",(user,telefone)).fetchone()
    if existe:
        return "❌ Este funcionário já está registado! Faz ENTRAR. <a href='/'>Voltar</a>"
    foto = salvar_foto(request.files.get("foto")) or "foto_perfil.png"
    con.execute("INSERT INTO trabalhadores (nome,user,telefone,codigo,foto) VALUES (?,?,?,?,?)",(nome,user,telefone,senha,foto)); con.commit()
    session["tipo"]="trab"; session["user"]=nome
    return redirect("/trabalhador")

@app.route("/entrar_trabalhador", methods=["POST"])
def entrar_trab():
    t=db().execute("SELECT * FROM trabalhadores WHERE user=? AND codigo=?",(request.form.get("user"),request.form.get("codigo"))).fetchone()
    if not t: return "User ou Código errado! <a href='/'>Voltar</a>"
    session["tipo"]="trab"; session["user"]=t["nome"]
    return redirect("/trabalhador")

@app.route("/entrar_dono", methods=["POST"])
def entrar_dono():
    if request.form.get("user")==ADMIN_USER and request.form.get("senha")==ADMIN_PASS:
        session["tipo"]="dono"; session["user"]="Dono"; return redirect("/admin")
    return "Dono ou senha errada! <a href='/'>Voltar</a>"

@app.route("/sair")
def sair():
    session.clear(); return redirect("/")

@app.route("/perfil")
def perfil():
    if "tipo" not in session: return redirect("/")
    con=db()
    if session["tipo"]=="cliente":
        user=con.execute("SELECT * FROM clientes WHERE telefone=?",(session.get("telefone"),)).fetchone()
    elif session["tipo"]=="trab":
        user=con.execute("SELECT * FROM trabalhadores WHERE nome=?",(session.get("user"),)).fetchone()
    else:
        user={"nome":"Dono Tonga","telefone":"840000000","foto":"foto_perfil.png","user":"admin"}
    return render_template("tudo.html", pagina="perfil", user=user, tipo=session["tipo"])

@app.route("/perfil/editar", methods=["POST"])
def perfil_editar():
    if "tipo" not in session: return redirect("/")
    nova_senha=request.form.get("senha"); novo_tel=request.form.get("telefone").strip(); novo_nome=request.form.get("nome")
    if not validar_numero(novo_tel):
        return "❌ Número tem de ter 9 números! <a href='/perfil'>Voltar</a>"
    foto=salvar_foto(request.files.get("foto"))
    con=db()
    if session["tipo"]=="cliente":
        if foto: con.execute("UPDATE clientes SET nome=?, telefone=?, senha=?, foto=? WHERE telefone=?",(novo_nome,novo_tel,nova_senha,foto,session.get("telefone")))
        else: con.execute("UPDATE clientes SET nome=?, telefone=?, senha=? WHERE telefone=?",(novo_nome,novo_tel,nova_senha,session.get("telefone")))
        session["user"]=novo_nome; session["telefone"]=novo_tel
    elif session["tipo"]=="trab":
        if foto: con.execute("UPDATE trabalhadores SET nome=?, telefone=?, codigo=?, foto=? WHERE nome=?",(novo_nome,novo_tel,nova_senha,foto,session.get("user")))
        else: con.execute("UPDATE trabalhadores SET nome=?, telefone=?, codigo=? WHERE nome=?",(novo_nome,novo_tel,nova_senha,session.get("user")))
        session["user"]=novo_nome
    con.commit(); return redirect("/perfil")

@app.route("/cliente")
def cliente():
    if session.get("tipo")!="cliente": return redirect("/")
    prods=db().execute("SELECT * FROM produtos").fetchall()
    return render_template("tudo.html", pagina="cliente", produtos=prods, nome=session.get("user"))

@app.route("/cliente/pedir", methods=["POST"])
def cliente_pedir():
    if session.get("tipo")!="cliente": return redirect("/")
    p=db().execute("SELECT * FROM produtos WHERE id=?",(request.form.get("produto_id"),)).fetchone()
    if p: db().execute("INSERT INTO vendas (produto,preco,quem) VALUES (?,?,?)",(p["nome"],p["preco"],f"Cliente: {session.get('user')}")); db().commit()
    return redirect("/cliente")

@app.route("/trabalhador")
def trabalhador():
    if session.get("tipo")!="trab": return redirect("/")
    prods=db().execute("SELECT * FROM produtos").fetchall()
    vendas=db().execute("SELECT * FROM vendas ORDER BY id DESC LIMIT 50").fetchall()
    total=db().execute("SELECT COALESCE(SUM(preco),0) FROM vendas").fetchone()[0]
    return render_template("tudo.html", pagina="trabalhador", produtos=prods, vendas=vendas, total=total, nome=session.get("user"))

@app.route("/trabalhador/vender", methods=["POST"])
def trab_vender():
    if session.get("tipo")!="trab": return redirect("/")
    p=db().execute("SELECT * FROM produtos WHERE id=?",(request.form.get("produto_id"),)).fetchone()
    if p: db().execute("INSERT INTO vendas (produto,preco,quem) VALUES (?,?,?)",(p["nome"],p["preco"],session.get("user"))); db().commit()
    return redirect("/trabalhador")

@app.route("/admin")
def admin():
    if session.get("tipo")!="dono": return redirect("/")
    con=db()
    return render_template("tudo.html", pagina="admin", produtos=con.execute("SELECT * FROM produtos").fetchall(), trabalhadores=con.execute("SELECT * FROM trabalhadores").fetchall(), clientes=con.execute("SELECT * FROM clientes").fetchall(), vendas=con.execute("SELECT * FROM vendas ORDER BY id DESC LIMIT 50").fetchall(), total=con.execute("SELECT COALESCE(SUM(preco),0) FROM vendas").fetchone()[0], hoje=con.execute("SELECT COALESCE(SUM(preco),0) FROM vendas WHERE date(data)=date('now')").fetchone()[0])

@app.route("/admin/add_produto", methods=["POST"])
def add_prod():
    if session.get("tipo")!="dono": return redirect("/")
    db().execute("INSERT INTO produtos (nome,categoria,preco,descricao,foto) VALUES (?,?,?,?,?)",(request.form.get("nome"),request.form.get("categoria"),request.form.get("preco"),request.form.get("descricao"),request.form.get("foto"))); db().commit(); return redirect("/admin")

@app.route("/admin/del_produto/<int:id>")
def del_prod(id):
    if session.get("tipo")!="dono": return redirect("/")
    db().execute("DELETE FROM produtos WHERE id=?",(id,)); db().commit(); return redirect("/admin")

@app.route("/admin/add_trab", methods=["POST"])
def add_trab():
    if session.get("tipo")!="dono": return redirect("/")
    codigo=request.form.get("codigo") or str(secrets.randbelow(9000)+1000)
    try: db().execute("INSERT INTO trabalhadores (nome,user,telefone,codigo) VALUES (?,?,?,?)",(request.form.get("nome"),request.form.get("user"),request.form.get("telefone"),codigo)); db().commit()
    except: return "Já existe esse funcionario! <a href='/admin'>Voltar</a>"
    return redirect("/admin")

@app.route("/admin/del_trab/<int:id>")
def del_trab(id):
    if session.get("tipo")!="dono": return redirect("/")
    db().execute("DELETE FROM trabalhadores WHERE id=?",(id,)); db().commit(); return redirect("/admin")

@app.route("/admin/limpar")
def limpar():
    if session.get("tipo")!="dono": return redirect("/")
    db().execute("DELETE FROM vendas"); db().commit(); return redirect("/admin")

if __name__=="__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)), debug=True)
