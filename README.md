# DoaTech — MVP inicial

Sistema acadêmico para registrar doações e acompanhar o estoque.

## Funcionalidades
- Cadastro de produtos recebidos.
- Consulta por nome ou categoria.
- Visualização do estoque e alerta para 5 unidades ou menos.
- Registro de saída de produtos.
- Banco de dados SQLite local.

## Tecnologias
Python, Flask, HTML, CSS e SQLite.

## Como executar no Windows
1. Instale o Python 3.
2. Abra o terminal nesta pasta.
3. Execute `py -m venv .venv`
4. Ative com `.venv\\Scripts\\activate`
5. Execute `pip install -r requirements.txt`
6. Execute `python app.py`
7. Abra `http://127.0.0.1:5000` no navegador.

O arquivo `doatech.db` é criado automaticamente. Use somente dados fictícios nos testes.

> Este projeto é um MVP acadêmico inicial e ainda precisa passar por testes e revisões.
## Testes automatizados

Para executar os testes do projeto, utilize:

pytest -v 

## Organização do projeto

O sistema utiliza Flask para gerenciar as rotas e SQLite para armazenar os dados. As páginas HTML ficam na pasta templates e os arquivos de estilo na pasta static.

## Qualidade

O projeto possui testes automatizados com pytest para verificar o funcionamento das páginas principais. O GitHub Actions executa esses testes a cada envio de alterações.