# TONGA'S BBQ - Sistema Completo Python

Preto + Dourado Premium. Cliente, Trabalhador e Dono.

## Estrutura
tongas/
  app.py
  .env
  requirements.txt
  README.md
  static/ -> foto1.jpg ... foto12.jpg, logo.jpg
  templates/ -> cliente.html, trabalhador.html, admin.html, login.html

## Como rodar
1. Instalar:
pip install -r requirements.txt

2. Mete as fotos em static/:
foto1.jpg até foto12.jpg

3. Rodar:
python app.py

4. Abrir:
Cliente: http://localhost:5000/
Trabalhador: http://localhost:5000/trabalhador (felix / 1234)
Dono: http://localhost:5000/admin (admin / tonga123)

## Mudar senhas
Edita o ficheiro .env

## Base de dados
SQLite automático: tongas.db