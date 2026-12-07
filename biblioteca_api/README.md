# API REST da Biblioteca

Projeto desenvolvido por Gabriela Yasmin da Conceição Viana para a avaliação prática de Desenvolvimento Back-End.

## Requisitos

- Python 3.10 ou superior
- pip

## Instalação e execução

No PowerShell, entre na pasta `biblioteca_api` e instale as dependências:

```powershell
cd biblioteca_api
python -m pip install -r requirements.txt
$env:JWT_SECRET_KEY = "substitua-por-uma-chave-secreta-com-32-caracteres-ou-mais"
$env:ADMIN_REGISTRATION_KEY = "defina-uma-chave-privada-para-criar-administradores"
python app.py
```

A API inicia em `http://127.0.0.1:5000`. O arquivo `biblioteca.db` e as tabelas são criados automaticamente. Configure valores próprios para as duas chaves antes de disponibilizar a aplicação; o segredo padrão do JWT serve somente para desenvolvimento local.

## Autenticação e perfis

O cadastro público cria usuários comuns. Para cadastrar o primeiro administrador, inclua a chave configurada em `ADMIN_REGISTRATION_KEY` no campo `chave_admin`:

```http
POST /cadastro
Content-Type: application/json
```

```json
{
	"nome": "Admin",
	"email": "admin@biblioteca.com",
	"senha": "troque-esta-senha",
	"perfil": "administrador",
	"chave_admin": "valor-configurado-no-ambiente"
}
```

Sem a chave correta, o cadastro com perfil de administrador é recusado. Faça login em `POST /login` e envie o token nas rotas protegidas:

```text
Authorization: Bearer SEU_TOKEN
```

As consultas GET são públicas. Todas as operações POST, PUT e DELETE de autores e livros exigem token de administrador. Usuários comuns recebem `403` nessas operações; requisições sem token recebem `401`.

## Endpoints

| Método | Endpoint | Acesso |
| --- | --- | --- |
| GET | `/autores` | Público |
| GET | `/autores/<id>` | Público |
| POST | `/autores` | Administrador |
| PUT | `/autores/<id>` | Administrador |
| DELETE | `/autores/<id>` | Administrador |
| GET | `/livros` | Público |
| GET | `/livros/<id>` | Público |
| POST | `/livros` | Administrador |
| PUT | `/livros/<id>` | Administrador |
| DELETE | `/livros/<id>` | Administrador |
| POST | `/cadastro` | Público; perfil comum |
| POST | `/login` | Público |
| GET | `/perfil` | JWT válido |

As respostas são JSON. Os principais status são `200` (sucesso), `201` (criado), `400` (dados inválidos ou exclusão bloqueada por relacionamento), `401` (sem token ou token inválido), `403` (perfil/chave sem permissão), `404` (registro inexistente) e `409` (e-mail duplicado).

## Testes

Execute a suíte automatizada a partir da pasta `biblioteca_api`:

```powershell
python -m unittest discover -s tests -v
```

Os testes usam um banco temporário e cobrem CRUD, relacionamento livro/autor, cadastro e login, autorização por perfil, erros e registros inexistentes. Para demonstrar os cenários no Postman ou Thunder Client, use a API em execução e registre as respostas de sucesso e erro para anexar como evidência da avaliação.

Uma coleção Postman importável está em `tests/biblioteca.postman_collection.json`. Defina `adminRegistrationKey` na coleção com o mesmo valor configurado em `ADMIN_REGISTRATION_KEY`; a coleção gera e reutiliza dados próprios para cada execução.
