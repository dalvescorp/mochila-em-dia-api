from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag
from sqlalchemy.exc import IntegrityError

from model import Materia, Session, Tarefa
from schemas import (BuscaSchema, FiltroSchema, ListaMateriasSchema,
                     ListaTarefasSchema, MateriaEditaSchema, MateriaSchema,
                     MateriaViewSchema, MensagemSchema, TarefaEditaSchema,
                     TarefaSchema, TarefaViewSchema, mostra_materia,
                     mostra_tarefa)

info = Info(title="Mochila em Dia", version="1.0.0",
            description="API para organizar as tarefas, provas e trabalhos da escola.")
app = OpenAPI(__name__, info=info)
CORS(app)

materia_tag = Tag(name="Matéria", description="Cadastro das matérias")
tarefa_tag = Tag(name="Tarefa", description="Tarefas, provas e trabalhos com data de entrega")


@app.get("/", doc_ui=False)
def home():
    return redirect("/openapi/swagger")


@app.post("/materia", tags=[materia_tag],
          responses={200: MateriaViewSchema, 409: MensagemSchema})
def add_materia(body: MateriaSchema):
    """Cadastra uma matéria

    O nome não pode repetir. A cor vai em hexadecimal, como #3b6fd4.
    """
    session = Session()
    materia = Materia(nome=body.nome, professor=body.professor, cor=body.cor)
    try:
        session.add(materia)
        session.commit()
        return mostra_materia(materia), 200
    except IntegrityError:
        return {"mensagem": "Já existe uma matéria com esse nome"}, 409
    finally:
        session.close()


@app.get("/materias", tags=[materia_tag], responses={200: ListaMateriasSchema})
def get_materias():
    """Lista as matérias em ordem alfabética

    Cada uma vem com o total de tarefas e quantas estão pendentes.
    """
    session = Session()
    materias = session.query(Materia).order_by(Materia.nome).all()
    resultado = {"materias": [mostra_materia(m) for m in materias]}
    session.close()
    return resultado, 200


@app.put("/materia", tags=[materia_tag],
         responses={200: MateriaViewSchema, 404: MensagemSchema, 409: MensagemSchema})
def edit_materia(body: MateriaEditaSchema):
    """Edita uma matéria

    Envie o id e só os campos que mudaram. O nome não pode repetir.
    """
    session = Session()
    materia = session.get(Materia, body.id)
    if not materia:
        session.close()
        return {"mensagem": "Matéria não encontrada"}, 404

    for campo, valor in body.model_dump(exclude_none=True, exclude={"id"}).items():
        setattr(materia, campo, valor)
    try:
        session.commit()
        return mostra_materia(materia), 200
    except IntegrityError:
        return {"mensagem": "Já existe uma matéria com esse nome"}, 409
    finally:
        session.close()


@app.delete("/materia", tags=[materia_tag],
            responses={200: MensagemSchema, 404: MensagemSchema})
def del_materia(query: BuscaSchema):
    """Remove uma matéria e as tarefas dela"""
    session = Session()
    materia = session.get(Materia, query.id)
    if not materia:
        session.close()
        return {"mensagem": "Matéria não encontrada"}, 404
    session.delete(materia)
    session.commit()
    session.close()
    return {"mensagem": "Matéria removida"}, 200


@app.post("/tarefa", tags=[tarefa_tag],
          responses={200: TarefaViewSchema, 404: MensagemSchema})
def add_tarefa(body: TarefaSchema):
    """Cadastra uma tarefa em uma matéria

    A data de entrega vai no formato AAAA-MM-DD.
    """
    session = Session()
    if not session.get(Materia, body.materia_id):
        session.close()
        return {"mensagem": "Matéria não encontrada"}, 404

    tarefa = Tarefa(titulo=body.titulo, descricao=body.descricao, tipo=body.tipo,
                    data_entrega=body.data_entrega, materia_id=body.materia_id)
    session.add(tarefa)
    session.commit()
    resultado = mostra_tarefa(tarefa)
    session.close()
    return resultado, 200


@app.get("/tarefas", tags=[tarefa_tag], responses={200: ListaTarefasSchema})
def get_tarefas(query: FiltroSchema):
    """Lista as tarefas pela data de entrega

    Pode filtrar por matéria. Cada tarefa vem com os dias restantes e a
    situação: concluida, atrasada, hoje ou no_prazo.
    """
    session = Session()
    busca = session.query(Tarefa)
    if query.materia_id:
        busca = busca.filter(Tarefa.materia_id == query.materia_id)
    tarefas = busca.order_by(Tarefa.data_entrega).all()
    resultado = {"tarefas": [mostra_tarefa(t) for t in tarefas]}
    session.close()
    return resultado, 200


@app.put("/tarefa", tags=[tarefa_tag],
         responses={200: TarefaViewSchema, 404: MensagemSchema})
def edit_tarefa(body: TarefaEditaSchema):
    """Edita uma tarefa

    Envie o id e só os campos que mudaram. Serve também para marcar como
    concluída (concluida: true) ou reabrir (concluida: false).
    """
    session = Session()
    tarefa = session.get(Tarefa, body.id)
    if not tarefa:
        session.close()
        return {"mensagem": "Tarefa não encontrada"}, 404

    # só altera os campos que vieram preenchidos
    dados = body.model_dump(exclude_none=True, exclude={"id"})
    if "materia_id" in dados and not session.get(Materia, dados["materia_id"]):
        session.close()
        return {"mensagem": "Matéria não encontrada"}, 404

    for campo, valor in dados.items():
        setattr(tarefa, campo, valor)
    session.commit()
    resultado = mostra_tarefa(tarefa)
    session.close()
    return resultado, 200


@app.delete("/tarefa", tags=[tarefa_tag],
            responses={200: MensagemSchema, 404: MensagemSchema})
def del_tarefa(query: BuscaSchema):
    """Remove uma tarefa"""
    session = Session()
    tarefa = session.get(Tarefa, query.id)
    if not tarefa:
        session.close()
        return {"mensagem": "Tarefa não encontrada"}, 404
    session.delete(tarefa)
    session.commit()
    session.close()
    return {"mensagem": "Tarefa removida"}, 200
