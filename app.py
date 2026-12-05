async function fazerLogin() {
  const phone = document.getElementById('phone').value;
  const password = document.getElementById('password').value;
  const errorEl = document.getElementById('login-error');

  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ phone, password })
    });
    const data = await res.json();

    if (data.success) {
      localStorage.setItem('tongas_user', JSON.stringify(data.user));
      mostrarDashboard(data.user);
    } else {
      errorEl.textContent = data.message || 'Erro ao entrar';
    }
  } catch (e) {
    errorEl.textContent = 'Erro de conexão com servidor';
  }
}

function mostrarDashboard(user) {
  document.getElementById('login-screen').classList.add('hidden');
  document.getElementById('dashboard-screen').classList.remove('hidden');
  document.getElementById('user-name').textContent = user.name;
  carregarDados();
}

async function carregarDados() {
  try {
    const dash = await (await fetch('/api/dashboard')).json();
    document.getElementById('vendas').textContent = dash.vendas_hoje + ' MT';
    document.getElementById('pedidos').textContent = dash.pedidos;
    document.getElementById('produtos-count').textContent = dash.produtos;
    document.getElementById('clientes').textContent = dash.clientes;

    const produtos = await (await fetch('/api/produtos')).json();
    const lista = document.getElementById('lista-produtos');
    lista.innerHTML = '';
    produtos.forEach(p => {
      const div = document.createElement('div');
      div.className = 'produto';
      div.innerHTML = '<span>' + p.nome + '</span><b>' + p.preco + ' MT</b>';
      lista.appendChild(div);
    });
  } catch (e) {
    console.log('Erro ao carregar dados', e);
  }
}

function sair() {
  localStorage.removeItem('tongas_user');
  document.getElementById('dashboard-screen').classList.add('hidden');
  document.getElementById('login-screen').classList.remove('hidden');
}
