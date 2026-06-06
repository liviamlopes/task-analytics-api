from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone

from app.database import Base, engine, get_db
from app.models import Task, PriorityEnum
from app import analytics

# 1. Comando de Ouro: Quando a API liga, ela lê nossos modelos e cria 
# as tabelas automaticamente no PostgreSQL se elas não existirem.
Base.metadata.create_all(bind=engine)

# 2. Inicializo a minha aplicação FastAPI com títulos e descrições para o Swagger UI.
app = FastAPI(
    title="Task Analytics API",
    description="API de tarefas com camada de analytics — case Artefact",
    version="1.0.0"
)

# --- Schemas (Formulários de Validação) ---

# O que o sistema exige receber quando alguém vai criar uma tarefa
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: PriorityEnum = PriorityEnum.medium

# O formato padrão que o sistema devolve para o usuário (inclui ID e datas)
class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: PriorityEnum
    completed: bool
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


# --- Endpoints CRUD (As Rotas do Sistema) ---

# Rota para Criar uma tarefa
@app.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    db_task = Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

# Rota para Listar todas as tarefas (com filtro opcional de concluídas)
@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(completed: Optional[bool] = None, db: Session = Depends(get_db)):
    query = db.query(Task)
    if completed is not None:
        query = query.filter(Task.completed == completed)
    return query.all()

# Rota para Buscar uma tarefa específica pelo ID
@app.get("/tasks/{task_id}", response_model=TaskOut)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

# Rota para Marcar uma tarefa como concluída e registrar o tempo exato
@app.patch("/tasks/{task_id}/complete", response_model=TaskOut)
def complete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.completed = True
    task.completed_at = datetime.now(timezone.utc) # Carimbo de conclusão em UTC
    db.commit()
    db.refresh(task)
    return task

# Rota para Excluir uma tarefa do banco de dados
@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()


# --- Endpoint de Analytics (O Coração do Case) ---

# Rota que chama o arquivo analítico para gerar os insights de produtividade
@app.get("/analytics/summary")
def get_summary(db: Session = Depends(get_db)):
    return analytics.generate_summary(db)