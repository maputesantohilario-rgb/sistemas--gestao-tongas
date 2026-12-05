from flask import Flask, send_from_directory, jsonify, request
import os

app = Flask(__name__, static_folder='static', static_url_path='/static')

@app.route('/')
def index():
    # Abre a tua página principal
    if os.path.exists('index.html'):
        return send_from_directory('.', 'index.html')
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def serve_file(path):
    # Serve os outros ficheiros (css, js, imagens)
    if os.path.exists(path):
        return send_from_directory('.', path)
    return send_from_directory('static', path)

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    phone = data.get('phone') or data.get('telefone')
    password = data.get('password') or data.get('senha')
    if phone and password:
        return jsonify({"success": True, "message": "Login ok"})
    return jsonify({"success": False, "message": "Falta telefone ou senha"}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
### Como colar:

*1.* No VS Code, abre o `app.py`
*2.* Seleciona tudo `Ctrl + A` e apaga
*3.* Cola esse código que te mandei
*4.* Guarda `Ctrl + S`

*5.* Depois faz push:
git add app.py
git commit -m "fix app.py para Flask"
git push
*6.* No Render, clica `Manual Deploy` > `Clear build cache & deploy`

Quando fizeres o push, manda print do log novo. Vai aparecer `gunicorn` e depois `Live` verde.
