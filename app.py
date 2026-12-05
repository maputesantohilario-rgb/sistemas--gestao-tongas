from flask import Flask, send_from_directory, jsonify, request
import os
app = Flask(__name__)

USERS_FIXOS = {
    "840000000": {"senha": "tongas2026", "nome": "Dono - Admin", "tipo": "admin"},
    "841111111": {"senha": "func2026", "nome": "Funcionário", "tipo": "funcionario"}
}
CLIENTES = {}

@app.route('/')
def index():
    # Procura o index em qualquer pasta
    for pasta in ['.', 'static', 'templates']:
        caminho = os.path.join(pasta, 'index.html')
        if os.path.exists(caminho):
            return send_from_directory(pasta, 'index.html')
    return "index.html não encontrado! Verifica se está em static/ ou na raiz", 404

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    phone = str(data.get('phone') or '')
    password = data.get('password') or ''
    if phone in USERS_FIXOS and USERS_FIXOS[phone]['senha'] == password:
        u = USERS_FIXOS[phone]
        return jsonify({"success": True, "nome": u['nome'], "tipo": u['tipo'], "phone": phone})
    if phone in CLIENTES and CLIENTES[phone]['senha'] == password:
        return jsonify({"success": True, "nome": CLIENTES[phone]['nome'], "tipo": "cliente", "phone": phone})
    return jsonify({"success": False, "message": "Telefone ou senha errada"}), 401

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}
    phone = str(data.get('phone') or '')
    password = data.get('password') or ''
    nome = data.get('nome') or 'Cliente'
    if not phone or not password:
        return jsonify({"success": False, "message": "Falta telefone ou senha"}), 400
    if phone in USERS_FIXOS or phone in CLIENTES:
        return jsonify({"success": False, "message": "Este número já existe"}), 400
    CLIENTES[phone] = {"senha": password, "nome": nome}
    return jsonify({"success": True, "nome": nome, "tipo": "cliente"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
