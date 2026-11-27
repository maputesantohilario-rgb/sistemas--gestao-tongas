from flask import Flask, render_template_string, request, redirect, url_for, session
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'tongas-secreto-123'

# DADOS EM MEMÓRIA
USUARIOS = {
    'admin': {'senha': 'tonga123', 'tipo': 'dono', 'nome': 'Tongas'},
    'func1': {'senha': '1234', 'tipo': 'funcionario', 'nome': 'Funcionário 1'}
}

produtos = [
    {'id': 1, 'nome': 'Arroz 10kg', 'preco': 850, 'estoque': 20},
    {'id': 2, 'nome': 'Óleo 1L', 'preco': 220, 'estoque': 35},
    {'id': 3, 'nome': 'Açúcar 2kg', 'preco': 180, 'estoque': 15},
]

vendas = []

# HTML BASE
BASE = """
<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tongas - Gestão</title>
<style>
body{font-family:Arial;background:#f4f4f4;margin:0;padding:20px}
.card{background:white;padding:20px;border-radius:10px;max-width:500px;margin:20px auto;box-shadow:0 2px 10px #ccc}
h1{color:#1a73e8;text-align:center}
input,select{width:100%;padding:12px;margin:8px 0;border:1px solid #ddd;border-radius:8px;box-sizing:border-box}
button{width:100%;padding:12px;background:#1a73e8;color:white;border:none;border-radius:8px;font-size:16px;cursor:pointer}
button:hover{background:#1557b0}
.btn2{background:#34a853}
.btn3{background:#ea4335}
a{color:#1a73e8;text-decoration:none}
.erro{color:red;text-align:center}
table{width:100%;border-collapse:collapse;margin-top:10px}
th,td{border:1px solid #ddd;padding:8px;text-align:left}
th{background:#1a73e8;color:white}
</style></head><body>
{% block conteudo %}{% endblock %}
</body></html>
"""

# PÁGINA INICIAL
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        tipo = request.form.get('tipo')
        session['tipo_escolhido'] = tipo
        return redirect(url_for('login'))
    html = BASE.replace("{% block conteudo %}{% endblock %}", """
    <div class="card">
        <h1>🏪 Sistemas Gestão Tongas</h1>
        <p style="text-align:center">Bem-vindo, Tongas!</p>
        <form method="POST">
            <label>Quem és?</label>
            <select name="tipo">
                <option value="dono">Dono</option>
                <option value="funcionario">Funcionário</option>
            </select>
            <button type="submit">Continuar →</button>
        </form>
    </div>
    """)
    return render_template_string(html)

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    erro = ""
    if request.method == 'POST':
        user = request.form.get('usuario')
        senha = request.form.get('senha')
        if user in USUARIOS and USUARIOS[user]['senha'] == senha:
            session['usuario'] = user
            session['nome'] = USUARIOS[user]['nome']
            session['tipo'] = USUARIOS[user]['tipo']
            return redirect(url_for('dashboard'))
        else:
            erro = "Usuário ou senha errados!"
    html = BASE.replace("{% block conteudo %}{% endblock %}", f"""
    <div class="card">
        <h1>🔐 Login</h1>
        <p style="text-align:center">Dono: admin / tonga123<br>Funcionário: func1 / 1234</p>
        <p class="erro">{erro}</p>
        <form method="POST">
            <input type="text" name="usuario" placeholder="Usuário" required>
            <input type="password" name="senha" placeholder="Senha" required>
            <button type="submit">Entrar</button>
        </form>
        <p style="text-align:center"><a href="/">← Voltar</a></p>
    </div>
    """)
    return render_template_string(html)

# DASHBOARD
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    total_vendas = sum(v['total'] for v in vendas)
    total_produtos = len(produtos)
    html = BASE.replace("{% block conteudo %}{% endblock %}", f"""
    <div class="card">
        <h1>Bem-vindo, {session.get('nome')}!</h1>
        <p>Tipo: {session.get('tipo')} | Hoje: {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
        <h3>📊 Resumo</h3>
        <p>💰 Total Vendas: {total_vendas} MZN</p>
        <p>📦 Produtos: {total_produtos}</p>
        <p>🧾 Nº Vendas: {len(vendas)}</p>
        <hr>
        <a href="/produtos"><button class="btn2">📦 Ver Produtos</button></a><br><br>
        <a href="/vender"><button>Vender Produto</button></a><br><br>
        <a href="/logout"><button class="btn3">Sair</button></a>
    </div>
    """)
    return render_template_string(html)

# PRODUTOS
@app.route('/produtos', methods=['GET', 'POST'])
def lista_produtos():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    linhas = "".join([f"<tr><td>{p['nome']}</td><td>{p['preco']} MZN</td><td>{p['estoque']}</td></tr>" for p in produtos])
    html = BASE.replace("{% block conteudo %}{% endblock %}", f"""
    <div class="card">
        <h1>📦 Produtos</h1>
        <table><tr><th>Nome</th><th>Preço</th><th>Estoque</th></tr>{linhas}</table>
        <br><a href="/dashboard">← Voltar ao Dashboard</a>
    </div>
    """)
    return render_template_string(html)

# VENDER
@app.route('/vender', methods=['GET', 'POST'])
def vender():
    if 'usuario' not in session:
        return redirect(url_for('login'))
    msg = ""
    if request.method == 'POST':
        pid = int(request.form.get('produto'))
        qtd = int(request.form.get('qtd'))
        for p in produtos:
            if p['id'] == pid and p['estoque'] >= qtd:
                p['estoque'] -= qtd
                total = p['preco'] * qtd
                vendas.append({'produto': p['nome'], 'qtd': qtd, 'total': total, 'data': datetime.now().strftime('%d/%m %H:%M')})
                msg = f"✅ Venda feita! {p['nome']} x{qtd} = {total} MZN"
            elif p['id'] == pid:
                msg = "❌ Estoque insuficiente!"
    opcoes = "".join([f"<option value='{p['id']}'>{p['nome']} - {p['preco']} MZN (Est: {p['estoque']})</option>" for p in produtos])
    html = BASE.replace("{% block conteudo %}{% endblock %}", f"""
    <div class="card">
        <h1>🛒 Nova Venda</h1>
        <p>{msg}</p>
        <form method="POST">
            <select name="produto">{opcoes}</select>
            <input type="number" name="qtd" value="1" min="1" required>
            <button type="submit">Vender</button>
        </form>
        <br><a href="/dashboard">← Voltar</a>
    </div>
    """)
    return render_template_string(html)

@app.route('/logout', methods=['GET'])
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
