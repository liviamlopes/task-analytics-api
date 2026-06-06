from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Task, PriorityEnum
from datetime import timezone

def generate_summary(db: Session) -> dict:
    # 1. Cálculos de Volume Volumétrico
    total      = db.query(func.count(Task.id)).scalar()
    completed  = db.query(func.count(Task.id)).filter(Task.completed == True).scalar()
    pending    = total - completed
    
    # Taxa de conclusão em porcentagem (evitando divisão por zero)
    rate       = round((completed / total * 100), 1) if total > 0 else 0.0

    # 2. Métrica Avançada: Tempo médio de conclusão por prioridade (em horas)
    completion_times = {}
    for priority in PriorityEnum:
        tasks = (
            db.query(Task)
            .filter(Task.priority == priority, Task.completed == True)
            .all()
        )
        if tasks:
            # Calculo a diferença entre a data de criação e a de conclusão de cada tarefa
            durations = [
                (t.completed_at.replace(tzinfo=timezone.utc) -
                 t.created_at.replace(tzinfo=timezone.utc)).total_seconds() / 3600
                for t in tasks
                if t.completed_at and t.created_at
            ]
            completion_times[priority.value] = round(sum(durations) / len(durations), 2) if durations else None
        else:
            completion_times[priority.value] = None

    # 3. Distribuição de tarefas por prioridade
    priority_dist = {}
    for priority in PriorityEnum:
        count = db.query(func.count(Task.id)).filter(Task.priority == priority).scalar()
        priority_dist[priority.value] = count

    # 4. Motor de Regras: O sistema analisa os números e decide qual conselho dar
    insight = _generate_insight(rate, completion_times)

    # Devolvemos tudo formatado em um JSON limpo
    return {
        "total_tasks": total,
        "completed": completed,
        "pending": pending,
        "completion_rate_pct": rate,
        "avg_completion_hours_by_priority": completion_times,
        "tasks_by_priority": priority_dist,
        "insight": insight
    }

def _generate_insight(rate: float, times: dict) -> str:
    # Uma lógica inteligente que simula o comportamento de uma IA básica de diagnóstico
    if rate == 0:
        return "Nenhuma tarefa concluída ainda. Comece pela de maior prioridade!"
    if rate < 40:
        return f"Taxa de conclusão baixa ({rate}%). Considere reduzir o número de tarefas simultâneas."
    if times.get("high") and times.get("low"):
        if times["high"] > times["low"]:
            return "Tarefas de alta prioridade estão demorando mais que as de baixa. Revise o planejamento."
    if rate >= 80:
        return f"Excelente ritmo! {rate}% de conclusão. Você está gerenciando bem suas prioridades."
    return f"Bom progresso com {rate}% de conclusão. Continue focando nas tarefas de alta prioridade."