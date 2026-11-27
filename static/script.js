// ===== TONGA'S BBQ - script.js COMPLETO =====

// Carrinho do cliente
let carrinho = [];

// Adicionar produto ao carrinho (Cliente)
function add(nome, preco) {
  carrinho.push({ nome: nome, preco: preco });
  renderCarrinho();
}

// Mostrar carrinho
function renderCarrinho() {
  let total = 0;
  let html = "";

  carrinho.forEach(function(item, i) {
    total += item.preco;
    html += "<p>" + item.nome + " - " + item.preco + " MT " +
      "<button onclick=\"carrinho.splice(" + i + ",1);renderCarrinho()\">x</button></p>";
  });

  let elItens = document.getElementById("itens");
  let elTotal = document.getElementById("total");

  if (elItens) elItens.innerHTML = html || "Vazio";
  if (elTotal) elTotal.innerText = total;
}

// Filtrar produtos por categoria (Cliente)
function filtrar(cat) {
  document.querySelectorAll(".card").forEach(function(c) {
    if (cat === "Todos" || c.dataset.cat === cat) {
      c.style.display = "block";
    } else {
      c.style.display = "none";
    }
  });
}

// Finalizar pedido (Cliente -> manda para app.py /comprar)
async function finalizar() {
  if (!carrinho.length) {
    alert("Carrinho vazio");
    return;
  }

  await fetch("/comprar", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ itens: carrinho })
  });

  alert("Pedido enviado! Obrigado 🔥");
  carrinho = [];
  renderCarrinho();
}

// Vender rápido (Trabalhador -> manda para app.py /vender)
async function vender(nome, preco) {
  let res = await fetch("/vender", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ nome: nome, preco: preco })
  });

  let data = await res.json();

  if (data.ok) {
    location.reload();
  } else {
    alert("Faz login primeiro");
  }
}