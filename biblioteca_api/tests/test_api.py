# Desenvolvido por: Gabriela Yasmin da Conceição Viana
import os
import sys
import tempfile
import unittest
from pathlib import Path
from werkzeug.security import check_password_hash

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


class BibliotecaAPITestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_db_path = database.DB_PATH
        database.DB_PATH = str(Path(self.temp_dir.name) / "biblioteca_test.db")
        database.criar_tabelas()

        self.original_admin_key = os.environ.get("ADMIN_REGISTRATION_KEY")
        self.original_jwt_key = os.environ.get("JWT_SECRET_KEY")
        os.environ["ADMIN_REGISTRATION_KEY"] = "admin-key-for-tests"
        os.environ["JWT_SECRET_KEY"] = "test-jwt-secret-with-at-least-32-bytes"

        import app as app_module

        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()

    def tearDown(self):
        database.DB_PATH = self.original_db_path
        self._restore_environment("ADMIN_REGISTRATION_KEY", self.original_admin_key)
        self._restore_environment("JWT_SECRET_KEY", self.original_jwt_key)
        self.temp_dir.cleanup()

    @staticmethod
    def _restore_environment(name, value):
        if value is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = value

    def cadastrar_administrador(self):
        return self.client.post("/cadastro", json={
            "nome": "Admin de Teste",
            "email": "admin@example.test",
            "senha": "senha-segura",
            "perfil": "administrador",
            "chave_admin": "admin-key-for-tests",
        })

    def obter_token(self, email="admin@example.test", senha="senha-segura"):
        resposta = self.client.post("/login", json={"email": email, "senha": senha})
        return resposta.json["access_token"]

    def criar_admin_e_headers(self):
        resposta = self.cadastrar_administrador()
        self.assertEqual(resposta.status_code, 201)
        return {"Authorization": f"Bearer {self.obter_token()}"}

    def test_cadastro_login_perfil_e_protecao_do_admin(self):
        resposta_usuario = self.client.post("/cadastro", json={
            "nome": "Usuário",
            "email": "user@example.test",
            "senha": "senha-usuario",
        })
        self.assertEqual(resposta_usuario.status_code, 201)
        self.assertEqual(resposta_usuario.json["perfil"], "usuario")

        conn = database.get_db_connection()
        senha_salva = conn.execute(
            "SELECT senha FROM usuarios WHERE email = ?", ("user@example.test",)
        ).fetchone()["senha"]
        conn.close()
        self.assertTrue(check_password_hash(senha_salva, "senha-usuario"))
        self.assertNotEqual(senha_salva, "senha-usuario")

        duplicado = self.client.post("/cadastro", json={
            "nome": "Outro",
            "email": "user@example.test",
            "senha": "senha",
        })
        self.assertEqual(duplicado.status_code, 409)

        sem_chave = self.client.post("/cadastro", json={
            "nome": "Admin falso",
            "email": "fake-admin@example.test",
            "senha": "senha",
            "perfil": "administrador",
        })
        self.assertEqual(sem_chave.status_code, 403)

        login_invalido = self.client.post("/login", json={
            "email": "user@example.test",
            "senha": "incorreta",
        })
        self.assertEqual(login_invalido.status_code, 401)

        self.assertEqual(self.cadastrar_administrador().status_code, 201)
        token = self.obter_token()
        self.assertEqual(self.client.get("/perfil").status_code, 401)
        perfil = self.client.get("/perfil", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(perfil.status_code, 200)
        self.assertEqual(perfil.json["perfil"], "administrador")

    def test_crud_autores_exige_administrador(self):
        headers = self.criar_admin_e_headers()
        self.assertEqual(self.client.post("/autores", json={"nome": "Anon"}).status_code, 401)
        self.assertEqual(self.client.post("/autores", headers=headers, json={}).status_code, 400)

        criado = self.client.post("/autores", headers=headers, json={
            "nome": "Autora Teste",
            "nacionalidade": "Brasil",
        })
        self.assertEqual(criado.status_code, 201)
        autor_id = criado.json["id"]
        self.assertEqual(self.client.get("/autores").status_code, 200)
        self.assertEqual(self.client.get(f"/autores/{autor_id}").status_code, 200)

        sem_token = self.client.put(f"/autores/{autor_id}", json={"nome": "Anon"})
        self.assertEqual(sem_token.status_code, 401)
        atualizado = self.client.put(
            f"/autores/{autor_id}", headers=headers, json={"nome": "Autora Atualizada"}
        )
        self.assertEqual(atualizado.status_code, 200)
        self.assertEqual(atualizado.json["nome"], "Autora Atualizada")
        self.assertEqual(self.client.delete(f"/autores/{autor_id}").status_code, 401)
        self.assertEqual(self.client.delete(f"/autores/{autor_id}", headers=headers).status_code, 200)
        self.assertEqual(self.client.get("/autores/999").status_code, 404)
        self.assertEqual(self.client.put("/autores/999", headers=headers, json={"nome": "X"}).status_code, 404)
        self.assertEqual(self.client.delete("/autores/999", headers=headers).status_code, 404)

    def test_crud_livros_join_e_chave_estrangeira(self):
        headers = self.criar_admin_e_headers()
        autor = self.client.post("/autores", headers=headers, json={"nome": "Autor do Livro"})
        autor_id = autor.json["id"]

        self.assertEqual(self.client.post("/livros", json={"titulo": "Anon", "autor_id": autor_id}).status_code, 401)
        self.assertEqual(self.client.post("/livros", headers=headers, json={"titulo": "Sem autor"}).status_code, 400)
        self.assertEqual(self.client.post("/livros", headers=headers, json={"titulo": "Inválido", "autor_id": 999}).status_code, 404)

        criado = self.client.post("/livros", headers=headers, json={
            "titulo": "Livro Teste",
            "ano": 2024,
            "autor_id": autor_id,
        })
        self.assertEqual(criado.status_code, 201)
        livro_id = criado.json["id"]
        lista = self.client.get("/livros")
        self.assertEqual(lista.status_code, 200)
        self.assertEqual(lista.json[0]["autor"]["nome"], "Autor do Livro")
        self.assertEqual(self.client.get(f"/livros/{livro_id}").status_code, 200)
        self.assertEqual(self.client.delete(f"/autores/{autor_id}", headers=headers).status_code, 400)

        sem_token = self.client.put(f"/livros/{livro_id}", json={"titulo": "Anon"})
        self.assertEqual(sem_token.status_code, 401)
        atualizado = self.client.put(
            f"/livros/{livro_id}", headers=headers, json={"titulo": "Livro Atualizado"}
        )
        self.assertEqual(atualizado.status_code, 200)
        self.assertEqual(self.client.delete(f"/livros/{livro_id}").status_code, 401)
        self.assertEqual(self.client.delete(f"/livros/{livro_id}", headers=headers).status_code, 200)
        self.assertEqual(self.client.delete(f"/autores/{autor_id}", headers=headers).status_code, 200)
        self.assertEqual(self.client.get("/livros/999").status_code, 404)
        self.assertEqual(self.client.put("/livros/999", headers=headers, json={"titulo": "X"}).status_code, 404)
        self.assertEqual(self.client.delete("/livros/999", headers=headers).status_code, 404)

    def test_usuario_comum_nao_pode_alterar_registros(self):
        admin_headers = self.criar_admin_e_headers()
        autor = self.client.post("/autores", headers=admin_headers, json={"nome": "Autor"})
        autor_id = autor.json["id"]
        livro = self.client.post("/livros", headers=admin_headers, json={
            "titulo": "Livro",
            "autor_id": autor_id,
        })
        livro_id = livro.json["id"]

        self.client.post("/cadastro", json={
            "nome": "Usuário comum",
            "email": "comum@example.test",
            "senha": "senha-comum",
        })
        user_token = self.obter_token("comum@example.test", "senha-comum")
        user_headers = {"Authorization": f"Bearer {user_token}"}

        self.assertEqual(self.client.post("/livros", headers=user_headers, json={
            "titulo": "Negado",
            "autor_id": autor_id,
        }).status_code, 403)
        self.assertEqual(self.client.post("/autores", headers=user_headers, json={"nome": "Negado"}).status_code, 403)
        self.assertEqual(self.client.put(f"/autores/{autor_id}", headers=user_headers, json={"nome": "Negado"}).status_code, 403)
        self.assertEqual(self.client.put(f"/livros/{livro_id}", headers=user_headers, json={"titulo": "Negado"}).status_code, 403)
        self.assertEqual(self.client.delete(f"/livros/{livro_id}", headers=user_headers).status_code, 403)

    def test_metodo_http_nao_permitido(self):
        self.assertEqual(self.client.patch("/autores").status_code, 405)


if __name__ == "__main__":
    unittest.main()