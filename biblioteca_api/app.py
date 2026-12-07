# Desenvolvido por: Gabriela Yasmin da Conceição Viana



import os

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager

from database import criar_tabelas
from routes.auth import auth_bp
from routes.autores import autores_bp
from routes.livros import livros_bp

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ.get(
    "JWT_SECRET_KEY",
    "development-only-change-this-jwt-secret-before-deployment-32-bytes",
)

jwt = JWTManager(app)
criar_tabelas()

app.register_blueprint(auth_bp)
app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)


@jwt.unauthorized_loader
def token_ausente(erro):
    return jsonify({"erro": "Token de autenticação ausente."}), 401


@jwt.invalid_token_loader
def token_invalido(erro):
    return jsonify({"erro": "Token inválido."}), 401


@jwt.expired_token_loader
def token_expirado(jwt_header, jwt_payload):
    return jsonify({"erro": "Token expirado."}), 401


@app.errorhandler(404)
def nao_encontrado(erro):
    return jsonify({"erro": "Recurso não encontrado."}), 404


@app.errorhandler(405)
def metodo_nao_permitido(erro):
    return jsonify({"erro": "Método HTTP não permitido."}), 405


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")