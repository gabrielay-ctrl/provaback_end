# Evidências dos Testes

Projeto desenvolvido por Gabriela Yasmin da Conceição Viana.

## Suíte automatizada

Comando executado na raiz do projeto:

```powershell
venv\Scripts\python -m unittest discover -s biblioteca_api\tests -v
```

Resultado verificado após as alterações:

```text
Ran 5 tests
OK
```

Os testes cobrem cadastro e login, hash de senha, JWT, perfil comum e administrador, CRUD de autores e livros, JOIN, chave estrangeira, erros HTTP e bloqueio das mutações sem permissão.

## Coleção Postman

A coleção importável está em `biblioteca.postman_collection.json` e cobre os cenários obrigatórios da avaliação. Foi executada com Newman 6.2.3, o runner CLI de coleções Postman, contra a API local usando um SQLite temporário:

```text
Requests: 22
Scripts de teste: 22
Asserções: 22
Falhas: 0
```

O banco usado nessa execução foi removido ao final; `biblioteca.db` não foi alterado. Para anexar capturas visuais da interface Postman ou Thunder Client, importe a coleção, configure `adminRegistrationKey` e execute-a contra a API local.