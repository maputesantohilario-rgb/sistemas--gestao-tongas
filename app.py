from flask import Flask, render_template_string, request, redirect, url_for, session
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'tongas-2026'

USUARIOS = {
    '840000000': {'senha': 'Tongas12345', 'tipo': 'admin', 'nome': 'Tongas CEO'},
    '841111111': {'senha': '1234', 'tipo': 'funcionario', 'nome': 'Funcionario'},
    '842222222': {'senha': '1234', 'tipo': 'cliente', 'nome': 'Cliente'},
}
produtos = [
    {'id':1,'nome':'🍔 Burger Tongas','preco':350,'estoque':20},
    {'id':2,'nome':'🍗 Frango BBQ','preco':450,'estoque':15},
    {'id':3,'nome':'🍟 Batata Frita','preco':150,'estoque':30},
    {'id':4,'nome':'🥤 Refrigerante','preco':100,'estoque':50},
]
vendas = [{'produto':'Burger Tongas','total':350,'data':'28/11','quem':'Cliente'}]
producao = []
caixa = [{'desc':'Venda Burger','valor':350,'tipo':'entrada'}]
fornecedores = []
encomendas = []
dividas = []
pessoas = [{'nome':'Tongas CEO','tipo':'Admin','tel':'840000000'},{'nome':'Funcionario','tipo':'Funcionario','tel':'841111111'}]
historico = ['Login Admin - 28/11 16:25']
sugestoes = []

# ===== LAYOUT COM MENU LATERAL =====
def layout(titulo, conteudo):
    nome = session.get('nome','Tongas')
    tipo = session.get('tipo','admin').upper()
    return f"""
<html><head><meta name="viewport" content="width=device-width, initial-scale=1"><meta charset="utf-8"><title>TONGAS - {titulo}</title>
<style>
*{{box-sizing:border-box;font-family:Arial}} body{{background:#121212;color:white;margin:0}}
.top{{display:flex;align-items:center;gap:10px;padding:12px;background:#1a120b;position:sticky;top:0;z-index:10}}
.logo{{font-size:28px;font-weight:900;letter-spacing:3px}} .sub{{color:#aaa;font-size:13px}}
.btn-top{{background:white;color:black;border:none;padding:10px 14px;border-radius:12px;font-weight:700;cursor:pointer}}
#menu{{position:fixed;top:0;left:-300px;width:280px;height:100%;background:#1a120b;z-index:20;transition:0.3s;padding:15px;overflow:auto}}
#menu.open{{left:0}} .overlay{{display:none;position:fixed;inset:0;background:rgba(0,0,0,0.5);z-index:15}} .overlay.show{{display:block}}
.menu-item{{display:block;padding:12px 14px;border-radius:12px;color:#e8dcc8;text-decoration:none;font-weight:700;font-size:16px;margin:4px 0}}
.menu-item.active{{background:#FFC700;color:black}} .sec{{color:#888;font-size:12px;letter-spacing:2px;margin:15px 0 5px;font-weight:800}}
.wrap{{padding:15px;max-width:600px;margin:0 auto}}
.card{{background:#1e1e1e;border:1px solid #333;padding:15px;border-radius:16px;margin:10px 0}}
input,select{{width:100%;padding:14px;border-radius:12px;border:1px solid #333;background:#2a2a2a;color:white;margin:6px 0;font-size:16px}}
.btn{{width:100%;padding:14px;background:#E8291C;color:white;border:none;border-radius:12px;font-weight:800;font-size:16px;cursor:pointer;margin-top:8px}}
.btn-amarelo{{background:#FFC700;color:black}} .btn-verde{{background:#22c55e;color:white}}
table{{width:100%;border-collapse:collapse}} th,td{{padding:10px;border-bottom:1px solid #333;text-align:left;font-size:14px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:10px}} .stat{{background:#1e1e1e;border:1px solid #333;padding:15px;border-radius:16px}} .stat b{{font-size:22px}}
a{{color:#FFC700}}
</style>
<script>function toggleMenu(){{document.getElementById('menu').classList.toggle('open');document.getElementById('ov').classList.toggle('show')}}</script>
</head><body>
<div class="top"><button class="btn-top" onclick="toggleMenu()">☰</button><div><div class="logo">TONGAS</div><div class="sub">Lanchonete & BBQ • Matola</div></div><div style="margin-left:auto">🔔 <a href="/logout" style="color:white">👤</a></div></div>
<div id="ov" class="overlay" onclick="toggleMenu()"></div>
<div id="menu">
<div style="font-weight:900;color:#888">ADMIN</div>
<a class="menu-item {'active' if titulo=='Dashboard' else ''}" href="/dashboard">🏠 Dashboard</a>
<a class="menu-item {'active' if titulo=='Produtos' else ''}" href="/produtos">🍔 Produtos</a>
<a class="menu-item {'active' if titulo=='Vendas' else ''}" href="/vendas">📦 Vendas</a>
<a class="menu-item {'active' if titulo=='Produção' else ''}" href="/producao">🏭 Produção</a>
<a class="menu-item {'active' if titulo=='Caixa' else ''}" href="/caixa">💰 Caixa / Despesas</a>
<a class="menu-item {'active' if titulo=='Fornecedores' else ''}" href="/fornecedores">🛒 Fornecedores / Compras</a>
<a class="menu-item {'active' if titulo=='Encomendas' else ''}" href="/encomendas">🎂 Encomendas</a>
<a class="menu-item {'active' if titulo=='Dívidas' else ''}" href="/dividas">💳 Dívidas</a>
<a class="menu-item {'active' if titulo=='Pessoas' else ''}" href="/pessoas">👥 Pessoas</a>
<a class="menu-item {'active' if titulo=='Painel Admin' else ''}" href="/admin">📊 Painel Admin</a>
<a class="menu-item {'active' if titulo=='Histórico' else ''}" href="/historico">📜 Histórico</a>
<a class="menu-item {'active' if titulo=='Sugestões' else ''}" href="/sugestoes">💡 Sugestões</a>
<div class="sec">CONTA</div>
<a class="menu-item {'active' if titulo=='Perfil' else ''}" href="/perfil">⚙️ Meu Perfil</a>
<a class="menu-item" href="/logout">🚪 Sair</a>
</div>
<div class="wrap"><h2>{titulo}</h2><p style="color:#aaa">Olá, {nome} • {tipo}</p>{conteudo}</div>
</body></html>
"""

def pagina(titulo, conteudo):
    if 'usuario' not in session: return redirect(url_for('index'))
    return render_template_string(layout(titulo, conteudo))

def form_produto():
    return "".join([f"<option value='{p['id']}'>{p['nome']} - {p['preco']} MZN</option>" for p in produtos])

# ===== LOGIN =====
@app.route('/', methods=['GET','POST'])
def index():
    erro=""
    if request.method=='POST':
        tel=request.form.get('telefone',''); senha=request.form.get('senha',''); tipo=request.form.get('tipo','admin'); modo=request.form.get('modo','entrar'); nome=request.form.get('nome','Cliente')
        if modo=='criar':
            USUARIOS[tel]={'senha':senha,'tipo':'cliente','nome':nome}; session.update({'usuario':tel,'nome':nome,'tipo':'cliente'}); return redirect('/dashboard')
        if tel in USUARIOS and USUARIOS[tel]['senha']==senha and USUARIOS[tel]['tipo']==tipo:
            session.update({'usuario':tel,'nome':USUARIOS[tel]['nome'],'tipo':tipo}); historico.append(f"Login {USUARIOS[tel]['nome']} - {datetime.now().strftime('%d/%m %H:%M')}"); return redirect('/dashboard')
        erro="Telefone, senha ou tipo errado!"
    return render_template_string(f"""
<html><head><meta name="viewport" content="width=device-width, initial-scale=1"><meta charset="utf-8"><style>*{{box-sizing:border-box;font-family:Arial}}body{{background:#FFF8ED;margin:0;padding:16px}}.titulo{{text-align:center;font-size:42px;letter-spacing:6px}}.card{{max-width:420px;margin:0 auto}}input{{width:100%;padding:16px;border-radius:14px;border:1px solid #eee;margin:8px 0;font-size:18px}}.tabs{{display:flex;background:#F5EEDD;border-radius:16px;padding:5px}}.tab{{flex:1;padding:12px;border:none;border-radius:12px;font-weight:700;cursor:pointer;background:transparent}}.tab.active{{background:#1a120b;color:white}}.btn{{width:100%;padding:16px;background:#E8291C;color:white;border:none;border-radius:14px;font-size:20px;font-weight:800}}</style>
<script>function t(x){{document.getElementById('tipo').value=x;document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));document.getElementById('b-'+x).classList.add('active')}}function m(x){{document.getElementById('modo').value=x;document.getElementById('nome-div').style.display=x=='criar'?'block':'none'}}</script></head><body>
<div style="text-align:center"><div style="font-weight:800">🍔 TONGAS</div><div class="titulo">TONGAS</div><p>Lanchonete & BBQ • Matola</p></div>
<form method="POST" class="card"><input type="hidden" name="tipo" id="tipo" value="admin"><input type="hidden" name="modo" id="modo" value="entrar">
<div class="tabs"><button type="button" id="b-admin" class="tab active" onclick="t('admin')">🟠 Admin</button><button type="button" id="b-funcionario" class="tab" onclick="t('funcionario')">🟢 Funcionário</button><button type="button" id="b-cliente" class="tab" onclick="t('cliente')">🔵 Cliente</button></div>
<div style="display:flex;gap:8px;margin:10px 0"><button type="button" onclick="m('entrar')" style="flex:1;padding:12px;border-radius:12px;font-weight:800">ENTRAR</button><button type="button" onclick="m('criar')" style="flex:1;padding:12px;border-radius:12px;font-weight:800">CRIAR CONTA</button></div>
<div id="nome-div" style="display:none"><input name="nome" placeholder="Teu nome"></div>
<input name="telefone" placeholder="840000000" value="840000000" required><input type="password" name="senha" placeholder="Senha" required>
<p style="color:red;text-align:center">{erro}</p><button class="btn">ENTRAR →</button><p style="text-align:center;color:#888">Admin: 840000000 / Tongas12345</p></form></body></html>""")

@app.route('/dashboard')
def dashboard():
    total=sum(v['total'] for v in vendas); saldo=sum(c['valor'] if c['tipo']=='entrada' else -c['valor'] for c in caixa)
    conteudo=f"""<div class="grid"><div class="stat"><div>💰 Vendas Hoje</div><b>{total} MZN</b></div><div class="stat"><div>📦 Produtos</div><b>{len(produtos)}</b></div><div class="stat"><div>🧾 Nº Vendas</div><b>{len(vendas)}</b></div><div class="stat"><div>💵 Caixa</div><b>{saldo} MZN</b></div></div>
    <div class="card"><h3>⚡ Acesso Rápido</h3><a href="/vendas"><button class="btn btn-amarelo">🛒 Nova Venda</button></a><a href="/produtos"><button class="btn">➕ Novo Produto</button></a><a href="/caixa"><button class="btn btn-verde">💰 Caixa</button></a></div>
    <div class="card"><h3>📊 Últimas Vendas</h3>{''.join([f"<p>• {v['produto']} - {v['total']} MZN ({v.get('data','')})</p>" for v in vendas[-5:]] )}</div>"""
    return pagina('Dashboard', conteudo)

@app.route('/produtos', methods=['GET','POST'])
def produtos_page():
    if request.method=='POST':
        produtos.append({'id':len(produtos)+1,'nome':request.form.get('nome'),'preco':int(request.form.get('preco')),'estoque':int(request.form.get('estoque'))})
    linhas="".join([f"<tr><td>{p['nome']}</td><td>{p['preco']} MZN</td><td>{p['estoque']}</td></tr>" for p in produtos])
    return pagina('Produtos', f"<div class='card'><h3>Adicionar Produto</h3><form method='POST'><input name='nome' placeholder='🍔 Nome' required><input name='preco' type='number' placeholder='Preço' required><input name='estoque' type='number' placeholder='Estoque' required><button class='btn'>Adicionar</button></form></div><div class='card'><table><tr><th>Produto</th><th>Preço</th><th>Est.</th></tr>{linhas}</table></div>")

@app.route('/vendas', methods=['GET','POST'])
def vendas_page():
    if request.method=='POST':
        pid=int(request.form.get('pid')); qtd=int(request.form.get('qtd',1))
        for p in produtos:
            if p['id']==pid and p['estoque']>=qtd:
                p['estoque']-=qtd; total=p['preco']*qtd; vendas.append({'produto':p['nome'],'total':total,'data':datetime.now().strftime('%d/%m %H:%M'),'quem':session.get('nome')}); caixa.append({'desc':f"Venda {p['nome']}",'valor':total,'tipo':'entrada'}); historico.append(f"Venda {p['nome']} - {total} MZN")
    linhas="".join([f"<tr><td>{v['produto']}</td><td>{v['total']} MZN</td><td>{v.get('quem','')}</td><td>{v.get('data','')}</td></tr>" for v in vendas])
    return pagina('Vendas', f"<div class='card'><h3>Nova Venda</h3><form method='POST'><select name='pid'>{form_produto()}</select><input name='qtd' type='number' value='1' min='1'><button class='btn btn-amarelo'>VENDER →</button></form></div><div class='card'><table><tr><th>Produto</th><th>Total</th><th>Quem</th><th>Data</th></tr>{linhas}</table></div>")

@app.route('/producao', methods=['GET','POST'])
def prod_page():
    if request.method=='POST': producao.append({'item':request.form.get('item'),'qtd':request.form.get('qtd'),'data':datetime.now().strftime('%d/%m %H:%M')})
    linhas="".join([f"<tr><td>{x['item']}</td><td>{x['qtd']}</td><td>{x['data']}</td></tr>" for x in producao])
    return pagina('Produção', f"<div class='card'><form method='POST'><input name='item' placeholder='Ex: 20 Burgers' required><input name='qtd' placeholder='Quantidade' required><button class='btn'>Registar Produção</button></form></div><div class='card'><table><tr><th>Item</th><th>Qtd</th><th>Data</th></tr>{linhas}</table></div>")

@app.route('/caixa', methods=['GET','POST'])
def caixa_page():
    if request.method=='POST': caixa.append({'desc':request.form.get('desc'),'valor':int(request.form.get('valor')),'tipo':request.form.get('tipo')})
    saldo=sum(c['valor'] if c['tipo']=='entrada' else -c['valor'] for c in caixa)
    linhas="".join([f"<tr><td>{c['desc']}</td><td>{'+' if c['tipo']=='entrada' else '-'}{c['valor']} MZN</td></tr>" for c in caixa])
    return pagina('Caixa', f"<div class='card'><h2>Saldo: {saldo} MZN</h2><form method='POST'><input name='desc' placeholder='Descrição' required><input name='valor' type='number' placeholder='Valor' required><select name='tipo'><option value='entrada'>Entrada 💰</option><option value='saida'>Despesa ❌</option></select><button class='btn'>Registar</button></form></div><div class='card'><table>{linhas}</table></div>")

@app.route('/fornecedores', methods=['GET','POST'])
def forn_page():
    if request.method=='POST': fornecedores.append({'nome':request.form.get('nome'),'item':request.form.get('item'),'valor':request.form.get('valor')})
    linhas="".join([f"<tr><td>{f['nome']}</td><td>{f['item']}</td><td>{f['valor']} MZN</td></tr>" for f in fornecedores])
    return pagina('Fornecedores', f"<div class='card'><form method='POST'><input name='nome' placeholder='Fornecedor' required><input name='item' placeholder='O que comprou?' required><input name='valor' type='number' placeholder='Valor' required><button class='btn'>Registar Compra</button></form></div><div class='card'><table><tr><th>Forn.</th><th>Item</th><th>Valor</th></tr>{linhas}</table></div>")

@app.route('/encomendas', methods=['GET','POST'])
def enc_page():
    if request.method=='POST': encomendas.append({'cliente':request.form.get('cliente'),'pedido':request.form.get('pedido'),'data':request.form.get('data')})
    linhas="".join([f"<tr><td>{e['cliente']}</td><td>{e['pedido']}</td><td>{e['data']}</td></tr>" for e in encomendas])
    return pagina('Encomendas', f"<div class='card'><form method='POST'><input name='cliente' placeholder='Nome cliente' required><input name='pedido' placeholder='Ex: 10 Burgers para festa' required><input name='data' type='date' required><button class='btn'>Nova Encomenda</button></form></div><div class='card'><table><tr><th>Cliente</th><th>Pedido</th><th>Data</th></tr>{linhas}</table></div>")

@app.route('/dividas', methods=['GET','POST'])
def div_page():
    if request.method=='POST': dividas.append({'quem':request.form.get('quem'),'valor':request.form.get('valor'),'desc':request.form.get('desc')})
    total=sum(int(d['valor']) for d in dividas) if dividas else 0
    linhas="".join([f"<tr><td>{d['quem']}</td><td>{d['valor']} MZN</td><td>{d['desc']}</td></tr>" for d in dividas])
    return pagina('Dívidas', f"<div class='card'><h3>Total a receber: {total} MZN</h3><form method='POST'><input name='quem' placeholder='Quem deve?' required><input name='valor' type='number' placeholder='Valor' required><input name='desc' placeholder='O que comprou fiado?'><button class='btn'>Registar Dívida</button></form></div><div class='card'><table><tr><th>Quem</th><th>Valor</th><th>Obs</th></tr>{linhas}</table></div>")

@app.route('/pessoas', methods=['GET','POST'])
def pes_page():
    if request.method=='POST': pessoas.append({'nome':request.form.get('nome'),'tipo':request.form.get('tipo'),'tel':request.form.get('tel')})
    linhas="".join([f"<tr><td>{p['nome']}</td><td>{p['tipo']}</td><td>{p['tel']}</td></tr>" for p in pessoas])
    return pagina('Pessoas', f"<div class='card'><form method='POST'><input name='nome' placeholder='Nome' required><select name='tipo'><option>Cliente</option><option>Funcionario</option><option>Fornecedor</option></select><input name='tel' placeholder='Telefone' required><button class='btn'>Adicionar Pessoa</button></form></div><div class='card'><table><tr><th>Nome</th><th>Tipo</th><th>Tel</th></tr>{linhas}</table></div>")

@app.route('/admin')
def admin_page():
    total=sum(v['total'] for v in vendas)
    return pagina('Painel Admin', f"<div class='card'><h3>👑 Painel CEO - Tongas</h3><p>Total Vendas: {total} MZN<br>Total Produtos: {len(produtos)}<br>Total Pessoas: {len(pessoas)}<br>Total Dívidas: {sum(int(d['valor']) for d in dividas) if dividas else 0} MZN<br>Total Encomendas: {len(encomendas)}</p><a href='/dashboard'><button class='btn btn-amarelo'>Voltar Dashboard</button></a></div>")

@app.route('/historico')
def hist_page():
    return pagina('Histórico', f"<div class='card'>{''.join([f'<p>• {h}</p>' for h in historico])}</div>")

@app.route('/sugestoes', methods=['GET','POST'])
def sug_page():
    if request.method=='POST': sugestoes.append(request.form.get('texto'))
    return pagina('Sugestões', f"<div class='card'><form method='POST'><input name='texto' placeholder='Tua sugestão...' required><button class='btn'>Enviar Sugestão</button></form></div><div class='card'>{''.join([f'<p>💡 {s}</p>' for s in sugestoes])}</div>")

@app.route('/perfil')
def perfil_page():
    return pagina('Perfil', f"<div class='card'><h3>👤 {session.get('nome')}</h3><p>Telefone: {session.get('usuario')}<br>Tipo: {session.get('tipo')}<br>Loja: TONGAS Lanchonete & BBQ - Matola</p><a href='/logout'><button class='btn'>Sair da Conta</button></a></div>")

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('index'))

if __name__=='__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',5000)))
