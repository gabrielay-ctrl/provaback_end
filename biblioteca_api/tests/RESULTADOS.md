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

## Postman

A coleção importável está em `biblioteca.postman_collection.json` e contém os cenários obrigatórios da avaliação. A coleção foi validada como JSON; as execuções automatizadas acima foram feitas com `unittest`, não pela interface do Postman. Para cumprir a evidência manual pedida pelo professor, execute a coleção no Postman ou Thunder Client e salve as capturas das respostas na entrega.