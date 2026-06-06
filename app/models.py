from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from datetime import datetime, timezone
from app.database import Base
import enum

# 1. Eu crio um "Enumerador" para travar as opções de prioridade.
# Isso impede que o usuário digite uma prioridade inválida (como "urgente" ou "baixa demaiss").
class PriorityEnum(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"

# 2. Eu defino a estrutura da tabela no banco de dados.
class Task(Base):
    __tablename__ = "tasks"  # Nome da tabela no PostgreSQL

    # Aqui eu listo o que cada tarefa terá:
    id           = Column(Integer, primary_key=True, index=True) # Identificador único de cada linha
    title        = Column(String, nullable=False)                # Título (obrigatório)
    description  = Column(String, nullable=True)                 # Descrição (opcional)
    priority     = Column(Enum(PriorityEnum), default=PriorityEnum.medium) # Prioridade padrão: média
    completed    = Column(Boolean, default=False)                # Se já foi concluída (começa como Falso)
    
    # 3. Eu registro a data e hora em que a tarefa entra no sistema de forma automática (usando o padrão universal UTC).
    created_at   = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Data de conclusão começa vazia porque a tarefa acaba de ser criada.
    completed_at = Column(DateTime, nullable=True)