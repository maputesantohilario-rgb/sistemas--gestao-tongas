# TONGA'S BBQ - FINAL - Polana Canico B, Rua Carlos Cardoso - 84 942 0808
# Versao corrigida para Render
import os, json, hashlib, secrets
from datetime import datetime
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, RedirectResponse

app = FastAPI()
DB = "tongas_db.json"

def load_db():
    if not os.path.exists(DB):
        admin = {"id":1,"nome":"Tonga CEO","tel":"849420808","senha":hashlib.sha256(b"tongas123").hexdigest(),"tipo":"Admin","is_admin":True,"foto":"","pontos":0}
        return {"users":[admin],"produtos":[
            {"id":1,"nome":"Prego no Pao + Batatas","preco":300,"stock":25,"foto":"/fundo.jpg","categoria":"Prego","desc":"Prego da casa + batatas - O famoso da vista!"},
            {"id":2,"nome":"Frango Grelhado Inteiro","preco":850,"stock":20,"foto":"https://images.unsplash.com/photo-1598103442097-8b74394b95c6?w=800","categoria":"Frango","desc":"Frango no carvao, tempero da casa"},
            {"id":3,"nome":"Costeleta de Vaca","preco":1200,"stock":15,"foto":"https://images.unsplash.com/photo-1544025162-d76694265947?w=800","categoria":"Vaca","desc":"Costeleta suculenta BBQ"},
            {"id":4,"nome":"Espetada Mista","preco":450,"stock":30,"foto":"https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800","categoria":"Espetadas","desc":"Vaca + frango + pimento"},
        ],"vendas":[],"encomendas":[],"dividas":[],"tokens":{}}
    return json.load(open(DB))
def save_db(db): json.dump(db, open(DB,"w"), indent=2)
def hash_pw(p): return hashlib.sha256(p.encode()).hexdigest()
def get_user(db, token):
    tel = db["tokens"].get(token)
    return next((u for u in db["users"] if u["tel"]==tel), None) if tel else None

HTML = r"""<!DOCTYPE html><html lang="pt"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TONGA'S BBQ - Good Is Nice</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:Arial,sans-serif;background:#F7F2E9;color:#2B1A0A}.hidden{display:none!important}
.login-page{display:flex;min-height:100vh}.login-left{flex:1.1;position:relative;overflow:hidden;background:#1A0A00}.login-left .bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.login-left .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15),rgba(0,0,0,.82))}
.login-left .txt{position:absolute;left:24px;right:24px;bottom:28px;color:#fff;z-index:2;text-align:center}.login-left .logo-login{width:230px;max-width:85%;border-radius:18px;border:3px solid #E8B84B;background:#fff;padding:6px;display:block;margin:0 auto 12px}
.login-left h1{font-size:48px;line-height:.95;margin:0}.login-left h1 i{color:#E8B84B}.login-left p{color:#EDE3D3;line-height:1.5}.tag{display:inline-block;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.3);padding:8px 12px;border-radius:999px;font-size:12px}
.login-right{flex:.9;display:flex;align-items:center;justify-content:center;padding:20px}.login-box{width:100%;max-width:400px;background:#fff;padding:24px;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.12)}
.login-logo{width:72px;height:72px;border-radius:50%;background:#fff;border:3px solid #E8B84B;display:flex;align-items:center;justify-content:center;overflow:hidden;margin:0 auto}.login-logo img{width:100%;height:100%;object-fit:cover}
.tabs2{display:flex;background:#F1E9DC;border-radius:999px;padding:4px;margin:14px 0}.tabs2 button{flex:1;border:none;background:transparent;padding:10px;border-radius:999px;cursor:pointer;font-weight:700}.tabs2 button.on{background:#111;color:#fff}
input,select{width:100%;padding:12px;border:1px solid #E3D9C8;border-radius:12px;margin:6px 0;font-size:15px}.pass{display:flex;gap:8px}.pass input{flex:1}.pass button{border:1px solid #E3D9C8;background:#F7F2E9;border-radius:12px;padding:0 14px;cursor:pointer}
.btn-main,.btn-gold,.btn-green,.btn-red,.btn-dark,.btn{border:none;padding:12px 16px;border-radius:12px;cursor:pointer;font-weight:700;font-size:14px}.btn-main{width:100%;background:#111;color:#fff}.btn-gold{width:100%;background:#E8B84B;color:#fff}.btn-green{background:#2E9E5B;color:#fff}.btn-red{background:#E74C3C;color:#fff}.btn-dark{background:#111;color:#fff}.btn{background:#EFE6D6;color:#2B1A0A}.msg{color:#C0392B;font-size:13px;text-align:center;min-height:18px}
.topbar{display:flex;justify-content:space-between;align-items:center;padding:12px 18px;background:#111;color:#fff;position:sticky;top:0;z-index:10}.brand{display:flex;gap:10px;align-items:center}.brand-logo{width:42px;height:42px;border-radius:50%;background:#fff;border:2px solid #E8B84B;overflow:hidden;display:flex;align-items:center;justify-content:center}.brand-logo img{width:100%;height:100%;object-fit:cover}.brand small{color:#CFC3AE}.top-actions{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.top-actions .btn{background:#2A2A2A;color:#fff}.avatar-top{width:38px;height:38px;border-radius:50%;object-fit:cover;cursor:pointer;border:2px solid #E8B84B}
.layout{display:flex;min-height:calc(100vh - 62px)}.sidebar{width:250px;background:#1F150C;color:#fff;padding:16px;flex-shrink:0}.sidebar h4{color:#E8B84B;font-size:12px;margin:18px 0 8px}.sidebar button{display:block;width:100%;text-align:left;background:transparent;color:#EDE3D3;border:1px solid #3A2C1A;padding:11px 12px;border-radius:10px;cursor:pointer;font-size:14px;margin-bottom:6px}.sidebar button.on,.sidebar button:hover{background:#E8B84B;color:#111;font-weight:700}.sidebar button.sair{color:#FF8A7A}.perfil{display:flex;gap:10px;align-items:center;background:#2A1D10;padding:10px;border-radius:12px}.perfil img{width:44px;height:44px;border-radius:50%;object-fit:cover}
.main{flex:1;padding:18px;max-width:1100px;margin:0 auto;width:100%}.card{background:#fff;border-radius:18px;padding:18px;box-shadow:0 6px 18px rgba(0,0,0,.06);margin-bottom:16px}.prod-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;margin:12px 0}.prod-card{background:#FFFBF2;border:1px solid #F5EEDD;border-radius:16px;padding:12px}.prod-card img{width:100%;height:130px;object-fit:cover;border-radius:12px}.linha{background:#FFFBF2!important;border:1px solid #F5EEDD;padding:12px;border-radius:12px;margin:8px 0;font-size:14px}.flex{display:flex;gap:8px;flex-wrap:wrap}.modal{position:fixed;inset:0;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;z-index:99;padding:16px}.modal .box{background:#fff;width:100%;max-width:460px;padding:20px;border-radius:18px;max-height:92vh;overflow:auto}.badge-pontos{background:#FFF3CD;padding:6px 12px;border-radius:999px;font-weight:800;font-size:13px}.pay-box{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0}.pay-box button{flex:1;padding:12px;border:2px solid #E3D9C8;background:#fff;border-radius:12px;font-weight:800;cursor:pointer}.pay-box button.on{background:#111;color:#fff}
@media(max-width:900px){.login-left{display:none}.layout{flex-direction:column}.sidebar{width:100%;display:none}.sidebar.open{display:block}}
</style></head><body>
<div id="loginPage" class="login-page">
<div class="login-left"><img class="bg" src="/fundo.jpg" onerror="this.src='https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=1400'"><div class="shade"></div><div class="txt"><img class="logo-login" src="/logo.png" onerror="this.style.display='none'"><h1>TONGA'S<br><i>BBQ</i></h1><p>Carne no ponto, sabor de Matola. Good Is Nice.</p><p style="font-size:13px;line-height:1.4">📍 Polana Caniço B, Rua Carlos Cardoso<br>📞 Ligue nos 84 942 0808</p><span class="tag">M-Pesa • e-Mola • WhatsApp • Recibos</span></div></div>
<div class="login-right"><div class="login-box"><div class="login-logo"><img src="/logo.png" onerror="this.parentElement.innerText='T'"></div><h2 style="text-align:center;margin:10px 0 2px;letter-spacing:2px">TONGA'S BBQ</h2><p style="text-align:center;color:#8A7A68;font-size:13px;margin:0">Polana Caniço B • Rua Carlos Cardoso</p><p style="text-align:center;color:#8A7A68;font-size:12px;margin:4px 0 0">📞 84 942 0808</p>
<div class="tabs2"><button id="tabLogin" class="on" onclick="mostrarLogin()">Entrar</button><button id="tabRegisto" onclick="mostrarRegisto()">Criar conta</button></div>
<div id="formLogin"><input id="loginTel" placeholder="Teu telefone • ex: 849420808" inputmode="numeric"><div class="pass"><input id="loginSenha" type="password" placeholder="Tua senha"><button type="button" onclick="mostrarSenha('loginSenha',this)">Ver</button></div><button class="btn-main" onclick="login()">Entrar</button><p class="msg" id="authMsg"></p><p style="text-align:center;font-size:12px;color:#888">Sem codigo. So telefone + senha.</p></div>
<div id="formRegistar" class="hidden"><input id="rNome" placeholder="Nome completo"><input id="rTel" placeholder="Telefone • ex: 841234567" inputmode="numeric"><div class="pass"><input id="rSenha" type="password" placeholder="Cria uma senha"><button type="button" onclick="mostrarSenha('rSenha',this)">Ver</button></div><button class="btn-gold" onclick="registar()">Criar conta</button><p class="msg" id="authMsg2"></p></div>
</div></div></div>
<div id="app" class="hidden"><header class="topbar"><div class="brand"><div class="brand-logo"><img src="/logo.png"></div><div><b>Tonga's BBQ</b><br><small>Polana Caniço B • <span id="dataTop"></span></small></div></div><div class="top-actions"><button class="btn" onclick="toggleMenu()">Menu</button><img id="meuAvatar" class="avatar-top" src="" onclick="abrirPerfil()"><button class="btn btn-dark" onclick="abrirPerfil()">Meu perfil</button><button class="btn" onclick="sair()">Sair</button></div></header>
<div class="layout"><aside class="sidebar" id="sidebar"><div class="perfil"><img id="sideFoto" src=""><div><b id="saudacao">Ola</b><br><small id="infoUser" style="color:#CFC3AE"></small><br><span id="meusPontos" class="badge-pontos"></span></div></div>
<h4>MENU</h4><div><button data-sec="produtosSec" onclick="mostrarSec('produtosSec',this)">🔥 MENU - Ver & Comprar</button><button data-sec="minhasEncomendasSec" onclick="mostrarSec('minhasEncomendasSec',this)">🛒 Minhas Encomendas</button></div>
<h4 id="tituloAdmin" class="hidden">ADMIN / CEO</h4><div id="menuAdmin" class="hidden"><button data-sec="dashSec" onclick="mostrarSec('dashSec',this)">📊 Dashboard</button><button data-sec="vendasSec" onclick="mostrarSec('vendasSec',this)">💰 Vender</button><button data-sec="pedidosSec" onclick="mostrarSec('pedidosSec',this)">📥 Pedidos de Encomendas</button><button data-sec="stockSec" onclick="mostrarSec('stockSec',this)">📦 Stock</button><button data-sec="dividasSec" onclick="mostrarSec('dividasSec',this)">💳 Dividas</button><button data-sec="pessoasSec" onclick="mostrarSec('pessoasSec',this)">👥 Pessoas</button></div>
<h4>Conta</h4><button onclick="abrirPerfil()">Trocar minha foto</button><button class="sair" onclick="sair()">Sair</button></aside>
<main class="main">
<div id="produtosSec" class="card"><h2>🔥 MENU TONGA'S BBQ</h2><p style="color:#888;font-size:13px">Polana Caniço B, Rua Carlos Cardoso • 84 942 0808 • Ganhas 1 ponto a cada 100 MT</p><input id="pesquisaProd" placeholder="Pesquisar... Ex: Prego" oninput="carregarDados()"><div id="gridProd" class="prod-grid"></div>
<div id="boxAddProd" class="hidden" style="border-top:2px dashed #E8B84B;padding-top:14px;margin-top:14px"><h3>➕ Adicionar Produto COM FOTO - So Admin</h3><input id="pNome" placeholder="Nome - ex: Prego no Pao"><input id="pPreco" type="number" placeholder="Preco MT"><input id="pStock" type="number" placeholder="Stock"><input id="pCat" placeholder="Categoria"><input id="pDesc" placeholder="Descricao"><label style="font-size:12px;font-weight:700">Foto do produto</label><input type="file" id="pFotoFile" accept="image/*" onchange="previewFoto(this)"><button class="btn" onclick="document.getElementById('pFotoFile').click()">📷 Tirar / Escolher Foto</button><img id="pFotoPrev" style="width:100%;height:140px;object-fit:cover;border-radius:12px;display:none;margin-top:8px"><input id="pFotoUrl" placeholder="Ou cola link da foto"><button class="btn btn-green" onclick="salvarProduto()">💾 Guardar Produto</button></div></div>
<div id="minhasEncomendasSec" class="card hidden"><h2>🛒 Minhas Encomendas</h2><div id="listaMinhasEnc"></div></div>
<div id="dashSec" class="card hidden"><h2>📊 Dashboard - So Admin</h2><p>Total Vendas: <b id="tVendas">0 MT</b> | Dividas: <b id="tDividas">0 MT</b> | Clientes: <b id="tClientes">0</b></p><div id="quemComprouGrid"></div></div>
<div id="vendasSec" class="card hidden"><h2>💰 Vender - So Admin</h2><select id="vProd"></select><input id="vQtd" type="number" value="1"><input id="vClienteTel" placeholder="Telefone do cliente"><label>Pagamento</label><div class="pay-box" id="payVendas"><button onclick="selPay('vendas','M-Pesa',this)" class="on">📱 M-Pesa</button><button onclick="selPay('vendas','e-Mola',this)">📱 e-Mola</button><button onclick="selPay('vendas','Dinheiro',this)">💵 Dinheiro</button><button onclick="selPay('vendas','Divida',this)">💳 Divida</button></div><input id="vPayNum" placeholder="Numero M-Pesa / e-Mola"><button class="btn btn-green" onclick="vender()">Confirmar Venda</button></div>
<div id="pedidosSec" class="card hidden"><h2>📥 Pedidos - So Admin</h2><div id="listaPedidosEnc"></div></div>
<div id="stockSec" class="card hidden"><h2>📦 Stock - So Admin</h2><div id="listaStock"></div></div>
<div id="dividasSec" class="card hidden"><h2>💳 Dividas - So Admin</h2><div id="listaDividas"></div></div>
<div id="pessoasSec" class="card hidden"><h2>👥 Pessoas - So Admin</h2><div id="listaPessoas"></div></div>
</main></div></div>
<div id="modalPerfil" class="modal hidden"><div class="box"><h2>Meu Perfil</h2><img id="perfilFoto" style="width:90px;height:90px;border-radius:50%;object-fit:cover;display:block;margin:0 auto"><input type="file" accept="image/*" onchange="trocarFoto(this)"><input id="perfilNome" placeholder="Nome"><button class="btn btn-green" style="width:100%" onclick="salvarPerfil()">Guardar</button><button class="btn" style="width:100%;margin-top:8px" onclick="fecharModal('modalPerfil')">Fechar</button></div></div>
<div id="modalEncomenda" class="modal hidden"><div class="box"><h2 id="encProdNome">Encomendar</h2><p id="encProdPreco"></p><input id="encQtd" type="number" value="1"><input id="encBairro" placeholder="Bairro / Local de entrega - ex: Polana Canico B"><label>Pagamento</label><div class="pay-box"><button onclick="selPay('enc','M-Pesa',this)" class="on">📱 M-Pesa</button><button onclick="selPay('enc','e-Mola',this)">📱 e-Mola</button><button onclick="selPay('enc','Dinheiro',this)">💵 Dinheiro na Entrega</button></div><input id="encPayNum" placeholder="Teu numero M-Pesa / e-Mola"><button class="btn btn-green" style="width:100%" onclick="confirmarEncomenda()">Confirmar Encomenda</button><button class="btn" style="width:100%;margin-top:8px" onclick="fecharModal('modalEncomenda')">Cancelar</button></div></div>
<div id="toast" style="position:fixed;bottom:22px;left:50%;transform:translateX(-50%);background:#1F150C;color:#fff;padding:12px 20px;border-radius:999px;z-index:9999;font-weight:700;display:none"></div>
<script>
let token=localStorage.getItem('token')||'';let ME=null,PRODS=[],ENC_PROD=null,PAY_V='M-Pesa',PAY_E='M-Pesa',FOTO_TEMP='';
function H(){return {'Content-Type':'application/json','Authorization':'Bearer '+token}}function toast(m){let t=document.getElementById('toast');t.innerText=m;t.style.display='block';clearTimeout(t._h);t._h=setTimeout(()=>t.style.display='none',2600)}
function mostrarLogin(){document.getElementById('formLogin').classList.remove('hidden');document.getElementById('formRegistar').classList.add('hidden');document.getElementById('tabLogin').classList.add('on');document.getElementById('tabRegisto').classList.remove('on')}
function mostrarRegisto(){document.getElementById('formLogin').classList.add('hidden');document.getElementById('formRegistar').classList.remove('hidden');document.getElementById('tabLogin').classList.remove('on');document.getElementById('tabRegisto').classList.add('on')}
function mostrarSenha(id,b){let e=document.getElementById(id);e.type=e.type==='password'?'text':'password';b.innerText=e.type==='password'?'Ver':'Esconder'}
function toggleMenu(){document.getElementById('sidebar').classList.toggle('open')}function fecharModal(id){document.getElementById(id).classList.add('hidden')}
function selPay(t,v,b){if(t==='vendas')PAY_V=v;else PAY_E=v;b.parentElement.querySelectorAll('button').forEach(x=>x.classList.remove('on'));b.classList.add('on')}
async function api(u,m,b){let r=await fetch(u,{method:m||'GET',headers:H(),body:b?JSON.stringify(b):undefined});let d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.detail||'Erro');return d}
async function login(){try{let d=await api('/api/login','POST',{tel:document.getElementById('loginTel').value.trim(),senha:document.getElementById('loginSenha').value});token=d.token;localStorage.setItem('token',token);await init();}catch(e){document.getElementById('authMsg').innerText=e.message}}
async function registar(){try{let d=await api('/api/register','POST',{nome:document.getElementById('rNome').value.trim(),tel:document.getElementById('rTel').value.trim(),senha:document.getElementById('rSenha').value});token=d.token;localStorage.setItem('token',token);toast('Bem-vindo ao Tonga\\'s!');await init();}catch(e){document.getElementById('authMsg2').innerText=e.message}}
function sair(){localStorage.removeItem('token');token='';location.reload()}
function mostrarSec(id,btn){if(ME&&!ME.is_admin){let proib=['dashSec','vendasSec','stockSec','dividasSec','pessoasSec','pedidosSec'];if(proib.includes(id)){alert('Como Cliente so podes ver MENU e Minhas Encomendas.');id='produtosSec';btn=document.querySelector('[data-sec="produtosSec"]');}}['produtosSec','minhasEncomendasSec','dashSec','vendasSec','pedidosSec','stockSec','dividasSec','pessoasSec'].forEach(s=>{let el=document.getElementById(s);if(el)el.classList.add('hidden')});let t=document.getElementById(id);if(t)t.classList.remove('hidden');document.querySelectorAll('.sidebar button[data-sec]').forEach(b=>b.classList.remove('on'));if(btn)btn.classList.add('on');document.getElementById('sidebar').classList.remove('open')}
async function init(){if(!token)return;try{ME=await api('/api/me');}catch(e){localStorage.removeItem('token');return}document.getElementById('loginPage').classList.add('hidden');document.getElementById('app').classList.remove('hidden');document.getElementById('saudacao').innerText='Ola, '+ME.nome;document.getElementById('infoUser').innerText=ME.tipo+' • '+ME.tel;document.getElementById('meusPontos').innerText='⭐ '+(ME.pontos||0)+' pontos';if(ME.foto){document.getElementById('meuAvatar').src=ME.foto;document.getElementById('sideFoto').src=ME.foto}if(ME.is_admin){document.getElementById('menuAdmin').classList.remove('hidden');document.getElementById('tituloAdmin').classList.remove('hidden');document.getElementById('boxAddProd').classList.remove('hidden')}document.getElementById('dataTop').innerText=new Date().toLocaleDateString('pt-MZ');await carregarDados();mostrarSec('produtosSec',document.querySelector('[data-sec="produtosSec"]'))}
async function carregarDados(){let d=await api('/api/dados');PRODS=d.produtos||[];let q=(document.getElementById('pesquisaProd').value||'').toLowerCase();let f=PRODS.filter(p=>p.nome.toLowerCase().includes(q));document.getElementById('gridProd').innerHTML=f.map(p=>`<div class="prod-card"><img src="${p.foto||''}" onerror="this.src='/fundo.jpg'"><h3 style="margin:8px 0 2px">${p.nome}</h3><p style="color:#888;font-size:12px;margin:0">${p.desc||''}</p><p><b>${p.preco} MT</b> • Stock: ${p.stock}</p><div class="flex"><button class="btn btn-green" onclick="abrirEncomenda(${p.id})">🛒 Comprar</button>${ME&&ME.is_admin?`<button class="btn btn-red" onclick="apagarProduto(${p.id})">Apagar</button>`:''}</div></div>`).join('')||'<p>Nenhum produto.</p>';document.getElementById('vProd').innerHTML=PRODS.map(p=>`<option value="${p.id}">${p.nome} - ${p.preco} MT</option>`).join('');document.getElementById('listaMinhasEnc').innerHTML=(d.minhas_encomendas||[]).map(e=>`<div class="linha"><b>${e.produto_nome} x${e.qtd}</b> - ${e.total} MT • ${e.pagamento}<br><span>${e.estado}</span> ${e.estado!=='Cancelada'&&e.estado!=='Entregue'?`<button class="btn btn-red" onclick="cancelarEnc(${e.id})">Cancelar</button>`:''}<br><small>${e.bairro||''} • ${e.data||''}</small></div>`).join('')||'<p>Sem encomendas.</p>';if(ME&&ME.is_admin){document.getElementById('tVendas').innerText=(d.total_vendas||0)+' MT';document.getElementById('tDividas').innerText=(d.total_dividas||0)+' MT';document.getElementById('tClientes').innerText=d.total_clientes||0;document.getElementById('listaPedidosEnc').innerHTML=(d.todas_encomendas||[]).map(e=>`<div class="linha"><b>${e.cliente_nome} - ${e.produto_nome} x${e.qtd}</b> - ${e.total} MT • ${e.pagamento}<br><span>${e.estado}</span><br><button class="btn" onclick="mudarEstadoEnc(${e.id},'Preparacao')">Preparacao</button><button class="btn" onclick="mudarEstadoEnc(${e.id},'Pronta')">Pronta</button><button class="btn btn-green" onclick="mudarEstadoEnc(${e.id},'Entregue')">Entregar</button><button class="btn btn-red" onclick="mudarEstadoEnc(${e.id},'Cancelada')">Cancelar</button></div>`).join('')||'<p>Sem pedidos.</p>';document.getElementById('listaStock').innerHTML=PRODS.map(p=>`<div class="linha"><b>${p.nome}</b> - Stock: ${p.stock} <button class="btn" onclick="addStock(${p.id})">+ Stock</button></div>`).join('');document.getElementById('listaDividas').innerHTML=(d.dividas||[]).map(x=>`<div class="linha"><b>${x.cliente_nome}</b> - ${x.valor} MT <button class="btn btn-green" onclick="pagarDivida(${x.id})">Marcar Pago</button></div>`).join('')||'<p>Sem dividas.</p>';document.getElementById('listaPessoas').innerHTML=(d.pessoas||[]).map(u=>`<div class="linha"><b>${u.nome}</b> - ${u.tel} • ${u.tipo} • ⭐ ${u.pontos||0}</div>`).join('');document.getElementById('quemComprouGrid').innerHTML=(d.ultimas_vendas||[]).map(v=>`<div class="linha"><b>${v.cliente_nome}</b> comprou ${v.produto_nome} - ${v.total} MT</div>`).join('');}}
function previewFoto(inp){let f=inp.files[0];if(!f)return;let r=new FileReader();r.onload=e=>{FOTO_TEMP=e.target.result;let im=document.getElementById('pFotoPrev');im.src=FOTO_TEMP;im.style.display='block'};r.readAsDataURL(f)}
async function salvarProduto(){try{let b={nome:document.getElementById('pNome').value,preco:parseFloat(document.getElementById('pPreco').value||0),stock:parseInt(document.getElementById('pStock').value||0),categoria:document.getElementById('pCat').value,desc:document.getElementById('pDesc').value,foto:FOTO_TEMP||document.getElementById('pFotoUrl').value};await api('/api/produto','POST',b);toast('Produto guardado COM FOTO!');FOTO_TEMP='';await carregarDados();}catch(e){alert(e.message)}}
async function apagarProduto(id){if(!confirm('Apagar?'))return;await api('/api/produto/'+id,'DELETE');await carregarDados()}
async function addStock(id){let q=prompt('Quanto adicionar?','10');if(!q)return;await api('/api/stock','POST',{id:parseInt(id),qtd:parseInt(q)});await carregarDados()}
function abrirEncomenda(id){ENC_PROD=PRODS.find(p=>p.id===id);document.getElementById('encProdNome').innerText=ENC_PROD.nome;document.getElementById('encProdPreco').innerText=ENC_PROD.preco+' MT';document.getElementById('modalEncomenda').classList.remove('hidden')}
async function confirmarEncomenda(){try{await api('/api/encomenda','POST',{produto_id:ENC_PROD.id,qtd:parseInt(document.getElementById('encQtd').value||1),bairro:document.getElementById('encBairro').value,pagamento:PAY_E,pay_num:document.getElementById('encPayNum').value});toast('Encomenda feita!');fecharModal('modalEncomenda');await carregarDados();}catch(e){alert(e.message)}}
async function cancelarEnc(id){if(!confirm('Cancelar?'))return;await api('/api/encomenda/'+id+'/cancelar','POST',{});await carregarDados()}
async function mudarEstadoEnc(id,est){await api('/api/encomenda/'+id+'/estado','POST',{estado:est});await carregarDados()}
async function vender(){try{await api('/api/venda','POST',{produto_id:parseInt(document.getElementById('vProd').value),qtd:parseInt(document.getElementById('vQtd').value||1),cliente_tel:document.getElementById('vClienteTel').value,pagamento:PAY_V,pay_num:document.getElementById('vPayNum').value});toast('Venda feita!');await carregarDados();}catch(e){alert(e.message)}}
async function pagarDivida(id){await api('/api/divida/'+id+'/pagar','POST',{});await carregarDados()}
function abrirPerfil(){document.getElementById('perfilNome').value=ME?ME.nome:'';document.getElementById('perfilFoto').src=ME&&ME.foto?ME.foto:'';document.getElementById('modalPerfil').classList.remove('hidden')}
function trocarFoto(inp){let f=inp.files[0];if(!f)return;let r=new FileReader();r.onload=e=>{document.getElementById('perfilFoto').src=e.target.result};r.readAsDataURL(f)}
async function salvarPerfil(){await api('/api/perfil','POST',{nome:document.getElementById('perfilNome').value,foto:document.getElementById('perfilFoto').src.includes('data:')?document.getElementById('perfilFoto').src:''});toast('Perfil guardado');fecharModal('modalPerfil');await init()}
init();</script></body></html>"""

@app.get("/", response_class=HTMLResponse)
async def home(): return HTML
@app.get("/logo.png")
async def logo():
    if os.path.exists("logo.png"): return FileResponse("logo.png")
    return RedirectResponse("https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800")
@app.get("/fundo.jpg")
async def fundo():
    if os.path.exists("fundo.jpg"): return FileResponse("fundo.jpg")
    return RedirectResponse("https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=1400")

@app.post("/api/register")
async def register(req: Request):
    b=await req.json(); db=load_db()
    if not b.get("nome") or not b.get("tel") or not b.get("senha"): return JSONResponse({"detail":"Preenche nome, telefone e senha"},400)
    if any(u["tel"]==b["tel"] for u in db["users"]): return JSONResponse({"detail":"Telefone ja existe"},400)
    u={"id":len(db["users"])+1,"nome":b["nome"],"tel":b["tel"],"senha":hash_pw(b["senha"]),"tipo":"Cliente","is_admin":False,"foto":"","pontos":0}
    db["users"].append(u); tok=secrets.token_hex(16); db["tokens"][tok]=u["tel"]; save_db(db); return {"token":tok}
@app.post("/api/login")
async def login(req: Request):
    b=await req.json(); db=load_db()
    u=next((x for x in db["users"] if x["tel"]==b.get("tel") and x["senha"]==hash_pw(b.get("senha",""))), None)
    if not u: return JSONResponse({"detail":"Telefone ou senha errada"},401)
    tok=secrets.token_hex(16); db["tokens"][tok]=u["tel"]; save_db(db); return {"token":tok}
def auth(req: Request):
    db=load_db(); tok=(req.headers.get("Authorization") or "").replace("Bearer ",""); u=get_user(db,tok)
    if not u: raise Exception("Nao autorizado")
    return db,u
@app.get("/api/me")
async def me(req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    return {"nome":u["nome"],"tel":u["tel"],"tipo":u["tipo"],"is_admin":u["is_admin"],"foto":u.get("foto",""),"pontos":u.get("pontos",0)}
@app.get("/api/dados")
async def dados(req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    minhas=[e for e in db["encomendas"] if e["cliente_tel"]==u["tel"]]
    for e in db["encomendas"]:
        p=next((x for x in db["produtos"] if x["id"]==e["produto_id"]),{}); e["produto_nome"]=p.get("nome","Produto")
    out={"produtos":db["produtos"],"minhas_encomendas":minhas}
    if u["is_admin"]:
        out.update({"todas_encomendas":db["encomendas"],"dividas":db["dividas"],"pessoas":db["users"],"total_vendas":sum(v["total"] for v in db["vendas"]),"total_dividas":sum(d["valor"] for d in db["dividas"] if not d.get("pago")),"total_clientes":len(db["users"]),"ultimas_vendas":db["vendas"][-10:]})
    return out
@app.post("/api/produto")
async def add_prod(req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    if not u["is_admin"]: return JSONResponse({"detail":"So Admin"},403)
    b=await req.json(); p={"id":max([x["id"] for x in db["produtos"]],default=0)+1,"nome":b["nome"],"preco":float(b.get("preco",0)),"stock":int(b.get("stock",0)),"categoria":b.get("categoria",""),"desc":b.get("desc",""),"foto":b.get("foto","")}; db["produtos"].append(p); save_db(db); return p
@app.delete("/api/produto/{pid}")
async def del_prod(pid:int, req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    db["produtos"]=[x for x in db["produtos"] if x["id"]!=pid]; save_db(db); return {"ok":True}
@app.post("/api/stock")
async def stock(req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    b=await req.json(); p=next((x for x in db["produtos"] if x["id"]==b["id"]),None)
    if p: p["stock"]+=int(b.get("qtd",0)); save_db(db)
    return {"ok":True}
@app.post("/api/encomenda")
async def encomenda(req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    b=await req.json(); p=next((x for x in db["produtos"] if x["id"]==b["produto_id"]),None)
    if not p or p["stock"]<int(b.get("qtd",1)): return JSONResponse({"detail":"Sem stock"},400)
    qtd=int(b.get("qtd",1)); total=p["preco"]*qtd; p["stock"]-=qtd; u["pontos"]=u.get("pontos",0)+int(total//100)
    e={"id":len(db["encomendas"])+1,"cliente_tel":u["tel"],"cliente_nome":u["nome"],"produto_id":p["id"],"qtd":qtd,"total":total,"pagamento":b.get("pagamento","M-Pesa"),"pay_num":b.get("pay_num",""),"bairro":b.get("bairro",""),"estado":"Recebida","data":datetime.now().strftime("%d/%m %H:%M")}
    db["encomendas"].append(e); save_db(db); return e
@app.post("/api/encomenda/{eid}/cancelar")
async def canc_enc(eid:int, req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    e=next((x for x in db["encomendas"] if x["id"]==eid),None)
    if e and e["estado"] not in ("Entregue","Cancelada"): e["estado"]="Cancelada"; save_db(db)
    return {"ok":True}
@app.post("/api/encomenda/{eid}/estado")
async def estado_enc(eid:int, req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    b=await req.json(); e=next((x for x in db["encomendas"] if x["id"]==eid),None)
    if e:
        e["estado"]=b.get("estado")
        if b.get("estado")=="Entregue": db["vendas"].append({"id":len(db["vendas"])+1,"cliente_nome":e["cliente_nome"],"produto_nome":next((x["nome"] for x in db["produtos"] if x["id"]==e["produto_id"]),""),"total":e["total"]})
        save_db(db)
    return {"ok":True}
@app.post("/api/venda")
async def venda(req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    b=await req.json(); p=next((x for x in db["produtos"] if x["id"]==b["produto_id"]),None)
    qtd=int(b.get("qtd",1)); total=p["preco"]*qtd; p["stock"]=max(0,p["stock"]-qtd)
    cliente=next((x for x in db["users"] if x["tel"]==b.get("cliente_tel")),{"nome":"Cliente Balcao"})
    if b.get("pagamento")=="Divida": db["dividas"].append({"id":len(db["dividas"])+1,"cliente_nome":cliente["nome"],"valor":total,"pagamento":"Divida","pago":False})
    else: db["vendas"].append({"id":len(db["vendas"])+1,"cliente_nome":cliente["nome"],"produto_nome":p["nome"],"total":total})
    save_db(db); return {"ok":True}
@app.post("/api/divida/{did}/pagar")
async def pagar_div(did:int, req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    d=next((x for x in db["dividas"] if x["id"]==did),None)
    if d: d["pago"]=True; save_db(db)
    return {"ok":True}
@app.post("/api/perfil")
async def perfil(req: Request):
    try: db,u=auth(req)
    except: return JSONResponse({"detail":"Nao autorizado"},401)
    b=await req.json(); u["nome"]=b.get("nome") or u["nome"]
    if b.get("foto"): u["foto"]=b["foto"]
    save_db(db); return {"ok":True}

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
