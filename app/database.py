import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 1. Eu busco o endereço do banco de dados. 
# Se o projeto estiver rodando no Docker, ele usa a URL do contêiner; se estiver local, usa o localhost.
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:admin123@localhost:5432/tasks_db")

# 2. Eu crio o "motor" (engine) que gerencia os disparos de comandos para o PostgreSQL.
engine = create_engine(DATABASE_URL)

# 3. Eu crio uma fábrica de sessões (SessionLocal). 
# Cada vez que o usuário fizer uma requisição na API, essa fábrica abre uma nova "conversa" com o banco.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Eu crio a classe Base. Ela é o molde que usaremos no próximo passo para criar nossas tabelas.
Base = declarative_base()

# 5. Esta função garante que a conversa com o banco seja aberta quando necessária e FECHADA logo em seguida.
# Na Engenharia de Dados, esquecer conexões abertas derruba o servidor; essa lógica evita esse problema.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()