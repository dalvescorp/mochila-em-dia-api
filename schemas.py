from datetime import date
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class MateriaSchema(BaseModel):
    """Dados para cadastrar uma matéria."""
    model_config = {"str_strip_whitespace": True, "json_schema_extra": {"example": {
        "nome": "Matemática", "professor": "Prof. Ana", "cor": "#3b6fd4"}}}

    nome: str = Field(min_length=1, max_length=60)
    professor: Optional[str] = Field(None, max_length=80)
    cor: str = Field("#3b6fd4", pattern="^#[0-9a-fA-F]{6}$", description="cor em hexadecimal")


class MateriaEditaSchema(BaseModel):
    """Só o id é obrigatório. Campo que não vier, ou vier nulo, fica como está."""
    model_config = {"str_strip_whitespace": True, "json_schema_extra": {"example": {
        "id": 1, "professor": "Prof. Bruno", "cor": "#2e8b57"}}}

    id: int
    nome: Optional[str] = Field(None, min_length=1, max_length=60)
    professor: Optional[str] = Field(None, max_length=80)
    cor: Optional[str] = Field(None, pattern="^#[0-9a-fA-F]{6}$", description="cor em hexadecimal")


class MateriaViewSchema(BaseModel):
    """Matéria devolvida pela API, com a contagem de tarefas."""
    id: int = 1
    nome: str = "Matemática"
    professor: Optional[str] = "Prof. Ana"
    cor: str = "#3b6fd4"
    total_tarefas: int = 4
    pendentes: int = 3


class ListaMateriasSchema(BaseModel):
    materias: List[MateriaViewSchema]


class TarefaSchema(BaseModel):
    """Dados para cadastrar uma tarefa."""
    model_config = {"str_strip_whitespace": True, "json_schema_extra": {"example": {
        "titulo": "Exercícios de frações, página 42", "descricao": "Levar régua",
        "tipo": "tarefa", "data_entrega": "2026-12-18", "materia_id": 1}}}

    titulo: str = Field(min_length=1, max_length=120)
    descricao: Optional[str] = Field(None, max_length=500)
    tipo: Literal["tarefa", "prova", "trabalho"] = "tarefa"
    data_entrega: date = Field(description="formato AAAA-MM-DD")
    materia_id: int


class TarefaEditaSchema(BaseModel):
    """Só o id é obrigatório. Campo que não vier, ou vier nulo, fica como está."""
    model_config = {"str_strip_whitespace": True, "json_schema_extra": {"example": {
        "id": 1, "concluida": True}}}

    id: int
    titulo: Optional[str] = Field(None, min_length=1, max_length=120)
    descricao: Optional[str] = Field(None, max_length=500)
    tipo: Optional[Literal["tarefa", "prova", "trabalho"]] = None
    data_entrega: Optional[date] = None
    materia_id: Optional[int] = None
    concluida: Optional[bool] = None


class TarefaViewSchema(BaseModel):
    """Tarefa devolvida pela API, já com a situação do prazo."""
    id: int = 1
    titulo: str = "Exercícios de frações, página 42"
    descricao: Optional[str] = "Levar régua"
    tipo: str = "tarefa"
    data_entrega: date = date(2026, 12, 18)
    concluida: bool = False
    materia_id: int = 1
    materia_nome: str = "Matemática"
    materia_cor: str = "#3b6fd4"
    dias_restantes: int = 2
    situacao: str = Field("no_prazo", description="concluida, atrasada, hoje ou no_prazo")


class ListaTarefasSchema(BaseModel):
    tarefas: List[TarefaViewSchema]


class BuscaSchema(BaseModel):
    id: int = Field(description="id do item")


class FiltroSchema(BaseModel):
    materia_id: Optional[int] = Field(None, description="mostra só as tarefas dessa matéria")


class MensagemSchema(BaseModel):
    mensagem: str = "Tarefa não encontrada"


def mostra_materia(materia):
    return {
        "id": materia.id,
        "nome": materia.nome,
        "professor": materia.professor,
        "cor": materia.cor,
        "total_tarefas": len(materia.tarefas),
        "pendentes": len([t for t in materia.tarefas if not t.concluida]),
    }


def mostra_tarefa(tarefa):
    dias = (tarefa.data_entrega - date.today()).days

    if tarefa.concluida:
        situacao = "concluida"
    elif dias < 0:
        situacao = "atrasada"
    elif dias == 0:
        situacao = "hoje"
    else:
        situacao = "no_prazo"

    return {
        "id": tarefa.id,
        "titulo": tarefa.titulo,
        "descricao": tarefa.descricao,
        "tipo": tarefa.tipo,
        "data_entrega": tarefa.data_entrega.isoformat(),
        "concluida": tarefa.concluida,
        "materia_id": tarefa.materia_id,
        "materia_nome": tarefa.materia.nome,
        "materia_cor": tarefa.materia.cor,
        "dias_restantes": dias,
        "situacao": situacao,
    }
