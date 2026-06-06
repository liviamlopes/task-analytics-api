\# Task Analytics API



Uma API REST em Python desenvolvida para o gerenciamento de tarefas (To-Do) com uma camada integrada de analytics de produtividade.



Este projeto é uma implementação prática e funcional da arquitetura proposta para o case técnico da Artefact.



\## 🚀 Tecnologias Utilizadas



\- \*\*FastAPI\*\* (Python) — Framework moderno e de alta performance para a construção da API.

\- \*\*PostgreSQL\*\* — Banco de dados relacional para persistência dos dados.

\- \*\*SQLAlchemy\*\* — ORM para mapeamento objeto-relational e consultas performáticas.

\- \*\*Docker \& Docker Compose\*\* — Orquestração e containerização completa do ambiente local.



\## 🏗️ Estrutura do Projeto



```text

task-analytics-api/

├── app/

│   ├── main.py          # Endpoints e inicialização da API

│   ├── models.py        # Modelos de dados do SQLAlchemy

│   ├── database.py      # Configuração de conexão com o PostgreSQL

│   └── analytics.py     # Lógica de agregação e insights automáticos

├── docker-compose.yml   # Definição dos serviços da API e do Banco

├── Dockerfile           # Instruções de build do container Python

├── requirements.txt     # Dependências do projeto

└── README.md            # Documentação

