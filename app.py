import os, sqlite3
from flask import Flask, render_template, request, redirect, session, jsonify
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "tongas")
DB = os.getenv("DATABASE", "tongas.db")

# ===== PRODUTOS INICIAIS =====
PRODUTOS = [
    (1, "Burger Tongas Gigante", "Burgers", 750, "Carne, queijo, alface", "foto1.jpg"),
    (2, "Mini Burgers (4)", "Burgers", 500, "4 mini burgers", "foto2.jpg"),
    (3, "Tosta + Batata Grande", "Tostas", 1000, "8 tostas + batata", "foto3.jpg"),
    (4, "Tosta + Batata Pequena", "Tostas", 450, "2 tostas + batata", "foto4.jpg"),
    (5, "Sanduíche Fresco", "Tostas", 350, "Alface, tomate, queijo", "foto5.jpg"),
    (6, "Batata Frita", "Tostas", 300, "Batata crocante", "foto6.jpg"),
    (7, "Wrap Queijo", "Wraps", 550, "Carne com queijo", "foto7.jpg"),
    (8, "Pizza Queijo", "Pizzas", 700, "Queijo e orégano", "foto8.jpg"),
    (9, "Pizza Mista", "Pizzas", 900, "Carne, queijo, legumes", "foto9.jpg"),
    (10, "Coca-Cola 350ml", "Bebidas", 300, "Gelada", "foto10.jpg"),
    (11, "Batido / Milkshake", "Bebidas", 450, "3 sabores", "foto11.jpg"),
    (12, "Sumo Natural", "Bebidas", 400, "Melancia e Ananás", "foto12.jpg"),
]

# ===== BANCO DE DADOS =====
def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.execute("""CREATE TABLE IF NOT EXISTS vendas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        produto TEXT, preco INTEGER, quem TEXT, cliente TEXT,
        data TEXT DEFAULT CURRENT_TIMESTAMP
    )""")
    con.execute("""CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY, nome TEXT, categoria TEXT,
        preco INTEGER, descricao TEXT, foto TEXT
    )""")
    con.execute("""CREATE TABLE IF NOT EXISTS trabalhadores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT, user TEXT, senha TEXT, ativo INTEGER DEFAULT 1
    )""")
    # Se não tem produtos, mete os iniciais
    if con.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] == 0:
        con.executemany("INSERT INTO produtos VALUES (?,?,?,?,?,?)", PRODUTOS)
    # Se não tem trabalhadores, cria Felix e JK
    if con.execute("SELECT COUNT(*) FROM trabalhadores").fetchone()[0] == 0:
        con.execute("INSERT INTO trabalhadores (nome,user,senha) VALUES (?,?,?)", ("Felix", "felix", "1234"))
        con.execute("INSERT INTO trabalhadores (nome,user,senha) VALUES (?,?,?)", ("JK", "jk", "1234"))
    con.commit()
    con.close()

init_db()

# ===== CLIENTE =====
@app.route("/")
def cliente():
    con = db()
    prods = con.execute("SELECT * FROM produtos").fetchall()
    con.close()
    return render_template("tudo.html", pagina="cliente", produtos=prods)

@app.route("/comprar", methods=["POST"])
def comprar():
    data = request.get_json()
    con = db()
    for item in data.get("itens", []):
        con.execute("INSERT INTO vendas (produto, preco, quem, cliente) VALUES (?,?,?,?)",
                    (item["nome"], item["preco"], "Cliente", "Balcão"))
    con.commit()
    con.close()
    return jsonify({"ok": True})

# ===== TRABALHADOR =====
@app.route("/trabalhador", methods=["GET", "POST"])
def trabalhador():
    if request.method == "POST":
        u = request.form.get("user")
        p = request.form.get("pass")
        con = db()
        t = con.execute("SELECT * FROM trabalhadores WHERE user=? AND senha=?", (u, p)).fetchone()
        con.close()
        if t:
            session["trab"] = t["nome"]
            return redirect("/trabalhador")
        return "Senha errada! <a href='/trabalhador'>Voltar</a>"

    if "trab" not in session:
        return render_template("tudo.html", pagina="login", titulo="Trabalhador", action="/trabalhador")

    con = db()
    prods = con.execute("SELECT * FROM produtos").fetchall()
    vendas = con.execute("SELECT * FROM vendas ORDER BY id DESC LIMIT 20").fetchall()
    total = con.execute("SELECT COALESCE(SUM(preco),0) FROM vendas").fetchone()[0]
    con.close()
    return render_template("tudo.html", pagina="trabalhador", produtos=prods, vendas=vendas, total=total, nome=session["trab"])

@app.route("/vender", methods=["POST"])
def vender():
    if "trab" not in session:
        return jsonify({"ok": False})
    d = request.get_json()
    con = db()
    con.execute("INSERT INTO vendas (produto, preco, quem, cliente) VALUES (?,?,?,?)",
                (d["nome"], d["preco"], session["trab"], d.get("cliente", "Balcão")))
    con.commit()
    con.close()
    return jsonify({"ok": True})

# ===== DONO / ADMIN =====
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("user") == os.getenv("ADMIN_USER", "admin") and request.form.get("pass") == os.getenv("ADMIN_PASS", "tonga123"):
            session["admin"] = True
            return redirect("/admin")
        return "Senha errada! <a href='/admin'>Voltar</a>"

    if not session.get("admin"):
        return render_template("tudo.html", pagina="login", titulo="Dono / Admin", action="/admin")

    con = db()
    total = con.execute("SELECT COALESCE(SUM(preco),0) FROM vendas").fetchone()[0]
    qtd = con.execute("SELECT COUNT(*) FROM vendas").fetchone()[0]
    vendas = con.execute("SELECT * FROM vendas ORDER BY id DESC LIMIT 50").fetchall()
    prods = con.execute("SELECT * FROM produtos").fetchall()
    trabs = con.execute("SELECT * FROM trabalhadores").fetchall()
    con.close()
    return render_template("tudo.html", pagina="admin", total=total, qtd=qtd, vendas=vendas, produtos=prods, trabalhadores=trabs, admin=True)

@app.route("/admin/add_produto", methods=["POST"])
def add_produto():
    if not session.get("admin"):
        return redirect("/admin")
    con = db()
    con.execute("INSERT INTO produtos (nome,categoria,preco,descricao,foto) VALUES (?,?,?,?,?)",
                (request.form["nome"], request.form["categoria"], request.form["preco"], request.form["descricao"], request.form["foto"]))
    con.commit()
    con.close()
    return redirect("/admin")

@app.route("/admin/del_produto/<int:id>")
def del_produto(id):
    if not session.get("admin"):
        return redirect("/admin")
    con = db()
    con.execute("DELETE FROM produtos WHERE id=?", (id,))
    con.commit()
    con.close()
    return redirect("/admin")

@app.route("/admin/add_trab", methods=["POST"])
def add_trab():
    if not session.get("admin"):
        return redirect("/admin")
    con = db()
    con.execute("INSERT INTO trabalhadores (nome,user,senha) VALUES (?,?,?)",
                (request.form["nome"], request.form["user"], request.form["senha"]))
    con.commit()
    con.close()
    return redirect("/admin")

@app.route("/admin/del_trab/<int:id>")
def del_trab(id):
    if not session.get("admin"):
        return redirect("/admin")
    con = db()
    con.execute("DELETE FROM trabalhadores WHERE id=?", (id,))
    con.commit()
    con.close()
    return redirect("/admin")

@app.route("/admin/limpar")
def limpar():
    if not session.get("admin"):
        return redirect("/admin")
    con = db()
    con.execute("DELETE FROM vendas")
    con.commit()
    con.close()
    return redirect("/admin")

# ===== LOGOUT =====
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ===== CORRER =====
if __name__ == "__main__":
    print("TONGA'S BBQ em http://localhost:5000")
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)