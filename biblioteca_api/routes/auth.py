# Desenvolvido por: Gabriela Yasmin da Conceição Viana
import hmac
import os
import sqlite3
from functools import wraps

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db_connection

auth_bp = Blueprint("auth", __name__)


def admin_required(view_function):
    @wraps(view_function)
    @jwt_required()
    def wrapped_view(*args, **kwargs):
        if get_jwt().get("perfil") != "administrador":
            return jsonify({"erro": "Acesso negado. Apenas administradores podem realizar esta operação."}), 403
        return view_function(*args, **kwargs)

    return wrapped_view


@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json() or {}
    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")
    perfil = dados.get("perfil", "usuario")

    if not nome or not email or not senha:
        return jsonify({"erro": "Os campos 'nome', 'email' e 'senha' são obrigatórios."}), 400

    if perfil not in ("usuario", "administrador"):
        return jsonify({"erro": "O campo 'perfil' deve ser 'usuario' ou 'administrador'."}), 400

    if perfil == "administrador":
        chave_configurada = os.environ.get("ADMIN_REGISTRATION_KEY")
        chave_informada = str(dados.get("chave_admin", ""))
        if not chave_configurada or not hmac.compare_digest(chave_informada, chave_configurada):
            return jsonify({"erro": "Chave de cadastro de administrador inválida ou não configurada."}), 403

    senha_hash = generate_password_hash(senha)

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, perfil),
        )
        conn.commit()
        usuario_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"erro": "E-mail já cadastrado."}), 409

    conn.close()
    return jsonify({
        "id": usuario_id,
        "nome": nome,
        "email": email,
        "perfil": perfil,
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json() or {}
    email = dados.get("email")
    senha = dados.get("senha")

    if not email or not senha:
        return jsonify({"erro": "Os campos 'email' e 'senha' são obrigatórios."}), 400

    conn = get_db_connection()
    usuario = conn.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
    conn.close()

    if not usuario or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "E-mail ou senha inválidos."}), 401

    token = create_access_token(
        identity=str(usuario["id"]),
        additional_claims={"perfil": usuario["perfil"]},
    )

    return jsonify({
        "access_token": token,
        "usuario": {
            "id": usuario["id"],
            "nome": usuario["nome"],
            "email": usuario["email"],
            "perfil": usuario["perfil"],
        },
    }), 200


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    usuario_id = int(get_jwt_identity())

    conn = get_db_connection()
    usuario = conn.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (usuario_id,),
    ).fetchone()
    conn.close()

    if not usuario:
        return jsonify({"erro": "Usuário não encontrado."}), 404

    return jsonify(dict(usuario)), 200