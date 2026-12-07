# Desenvolvido por: Gabriela Yasmin da Conceição Viana
import sqlite3
from flask import Blueprint, jsonify, request
from database import get_db_connection
from routes.auth import admin_required

autores_bp = Blueprint("autores", __name__)


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conn = get_db_connection()
    autores = conn.execute("SELECT * FROM autores").fetchall()
    conn.close()
    return jsonify([dict(autor) for autor in autores]), 200


@autores_bp.route("/autores/<int:id>", methods=["GET"])
def consultar_autor(id):
    conn = get_db_connection()
    autor = conn.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()
    conn.close()

    if not autor:
        return jsonify({"erro": "Autor não encontrado."}), 404

    return jsonify(dict(autor)), 200


@autores_bp.route("/autores", methods=["POST"])
@admin_required
def cadastrar_autor():
    dados = request.get_json() or {}
    nome = dados.get("nome")
    nacionalidade = dados.get("nacionalidade")

    if not nome:
        return jsonify({"erro": "O campo 'nome' é obrigatório."}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
        (nome, nacionalidade),
    )
    conn.commit()
    autor_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id": autor_id,
        "nome": nome,
        "nacionalidade": nacionalidade,
    }), 201


@autores_bp.route("/autores/<int:id>", methods=["PUT"])
@admin_required
def atualizar_autor(id):
    conn = get_db_connection()
    autor = conn.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()

    if not autor:
        conn.close()
        return jsonify({"erro": "Autor não encontrado."}), 404

    dados = request.get_json() or {}
    nome = dados.get("nome", autor["nome"])
    nacionalidade = dados.get("nacionalidade", autor["nacionalidade"])

    if not nome:
        conn.close()
        return jsonify({"erro": "O campo 'nome' não pode ser vazio."}), 400

    conn.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (nome, nacionalidade, id),
    )
    conn.commit()
    conn.close()

    return jsonify({
        "id": id,
        "nome": nome,
        "nacionalidade": nacionalidade,
    }), 200


@autores_bp.route("/autores/<int:id>", methods=["DELETE"])
@admin_required
def excluir_autor(id):
    conn = get_db_connection()
    autor = conn.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()

    if not autor:
        conn.close()
        return jsonify({"erro": "Autor não encontrado."}), 404

    try:
        conn.execute("DELETE FROM autores WHERE id = ?", (id,))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"erro": "Não é possível excluir um autor que possui livros cadastrados."}), 400

    conn.close()
    return jsonify({"mensagem": "Autor excluído com sucesso."}), 200