# API REST da Biblioteca

Projeto de Gabriela Yasmin da Conceição Viana para a avaliação prática de Desenvolvimento Back-End. A implementação completa está em [`biblioteca_api/`](biblioteca_api/), com Flask, SQLite, JWT, Blueprints e testes.

## Executar

No PowerShell, na raiz do repositório:

```powershell
cd biblioteca_api
python -m pip install -r requirements.txt
$env:JWT_SECRET_KEY = "substitua-por-uma-chave-secreta-com-32-caracteres-ou-mais"
$env:ADMIN_REGISTRATION_KEY = "defina-uma-chave-privada-para-criar-administradores"
python app.py
```

A API ficará disponível em `http://127.0.0.1:5000`. Consulte [o README completo](biblioteca_api/README.md) para detalhes de endpoints, autenticação e status HTTP.

## Testes

```powershell
python -m unittest discover -s tests -v
```

Ao executar esse comando, esteja dentro de `biblioteca_api`. A coleção Postman e o resultado dos testes estão em [`biblioteca_api/tests/`](biblioteca_api/tests/).