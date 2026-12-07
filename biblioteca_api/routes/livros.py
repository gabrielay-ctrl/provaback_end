# Desenvolvido por: Gabriela Yasmin da Conceição Viana
from flask import Blueprint, jsonify, request
from database import get_db_connection
from routes.auth import admin_required

livros_bp = Blueprint("livros", __name__)


@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    conn = get_db_connection()
    query = """
        SELECT
            livros.id,
            livros.titulo,
            livros.ano,
            livros.autor_id,
            autores.nome AS autor_nome,
            autores.nacionalidade AS autor_nacionalidade
        FROM livros
        INNER JOIN autores ON livros.autor_id = autores.id
    """
    rows = conn.execute(query).fetchall()
    conn.close()

    resultado = []
    for row in rows:
        resultado.append({
            "id": row["id"],
            "titulo": row["titulo"],
            "ano": row["ano"],
            "autor_id": row["autor_id"],
            "autor": {
                "id": row["autor_id"],
                "nome": row["autor_nome"],
                "nacionalidade": row["autor_nacionalidade"],
            },
        })

    return jsonify(resultado), 200


@livros_bp.route("/livros/<int:id>", methods=["GET"])
def consultar_livro(id):
    conn = get_db_connection()
    query = """
        SELECT
            livros.id,
            livros.titulo,
            livros.ano,
            livros.autor_id,
            autores.nome AS autor_nome,
            autores.nacionalidade AS autor_nacionalidade
        FROM livros
        INNER JOIN autores ON livros.autor_id = autores.id
        WHERE livros.id = ?
    """
    row = conn.execute(query, (id,)).fetchone()
    conn.close()

    if not row:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify({
        "id": row["id"],
        "titulo": row["titulo"],
        "ano": row["ano"],
        "autor_id": row["autor_id"],
        "autor": {
            "id": row["autor_id"],
            "nome": row["autor_nome"],
            "nacionalidade": row["autor_nacionalidade"],
        },
    }), 200


@livros_bp.route("/livros", methods=["POST"])
@admin_required
def cadastrar_livro():
    dados = request.get_json() or {}
    titulo = dados.get("titulo")
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    if not titulo or not autor_id:
        return jsonify({"erro": "Os campos 'titulo' e 'autor_id' são obrigatórios."}), 400

    conn = get_db_connection()
    autor = conn.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if not autor:
        conn.close()
        return jsonify({"erro": "Autor informado não encontrado."}), 404

    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (titulo, ano, autor_id),
    )
    conn.commit()
    livro_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "id": livro_id,
        "titulo": titulo,
        "ano": ano,
        "autor_id": autor_id,
        "autor": dict(autor),
    }), 201


@livros_bp.route("/livros/<int:id>", methods=["PUT"])
@admin_required
def atualizar_livro(id):
    conn = get_db_connection()
    livro = conn.execute("SELECT * FROM livros WHERE id = ?", (id,)).fetchone()

    if not livro:
        conn.close()
        return jsonify({"erro": "Livro não encontrado."}), 404

    dados = request.get_json() or {}
    titulo = dados.get("titulo", livro["titulo"])
    ano = dados.get("ano", livro["ano"])
    autor_id = dados.get("autor_id", livro["autor_id"])

    if not titulo:
        conn.close()
        return jsonify({"erro": "O campo 'titulo' não pode ser vazio."}), 400

    autor = conn.execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if not autor:
        conn.close()
        return jsonify({"erro": "Autor informado não encontrado."}), 404

    conn.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (titulo, ano, autor_id, id),
    )
    conn.commit()
    conn.close()

    return jsonify({
        "id": id,
        "titulo": titulo,
        "ano": ano,
        "autor_id": autor_id,
        "autor": dict(autor),
    }), 200


@livros_bp.route("/livros/<int:id>", methods=["DELETE"])
@admin_required
def excluir_livro(id):
    conn = get_db_connection()
    livro = conn.execute("SELECT * FROM livros WHERE id = ?", (id,)).fetchone()

    if not livro:
        conn.close()
        return jsonify({"erro": "Livro não encontrado."}), 404

    conn.execute("DELETE FROM livros WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return jsonify({"mensagem": "Livro excluído com sucesso."}), 200