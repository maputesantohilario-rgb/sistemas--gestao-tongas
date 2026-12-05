from flask import Flask, jsonify, request, send_from_directory
import os

app = Flask(__name__, static_folder='static', static_url_path='')

# Utilizador fixo para teste
USERS = {
    "840000000": {"password": "Tongas12345", "name": "Admin Tongas", "role": "admin"}
}

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    phone = str(data.get('phone', '')).strip()
    password = str(data.get('password', '')).strip()

    user = USERS.get(phone)
    if user and user['password'] == password:
        return jsonify({
            "success": True,
            "user": {"name": user['name'], "role": user['role'], "phone": phone}
        })
    return jsonify({"success": False, "message": "Telefone ou senha incorretos"}), 401

@app.route('/api/dashboard')
def dashboard():
    return jsonify({
        "vendas_hoje": 12500,
        "pedidos": 42,
        "produtos": 18,
        "clientes": 120
    })

@app.route('/api/produtos')
def produtos():
    return jsonify([
        {"id": 1, "nome": "Frango Grelhado", "preco": 450, "stock": 20},
        {"id": 2, "nome": "Costela BBQ", "preco": 650, "stock": 12},
        {"id": 3, "nome": "Hamburguer Tongas", "preco": 350, "stock": 30},
        {"id": 4, "nome": "Batata Frita", "preco": 150, "stock": 50}
    ])

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
