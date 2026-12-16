import os
from datetime import datetime

from sqlalchemy import (Boolean, Column, Date, DateTime, ForeignKey, Integer,
                        String, create_engine)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

os.makedirs("database", exist_ok=True)

engine = create_engine("sqlite:///database/mochila.sqlite3")
Session = sessionmaker(bind=engine)
Base = declarative_base()


class Materia(Base):
    __tablename__ = "materia"

    id = Column(Integer, primary_key=True)
    nome = Column(String(60), unique=True, nullable=False)
    professor = Column(String(80))
    cor = Column(String(7), default="#3b6fd4")

    # apagar a matéria apaga as tarefas dela também
    tarefas = relationship("Tarefa", back_populates="materia",
                           cascade="all, delete-orphan")


class Tarefa(Base):
    __tablename__ = "tarefa"

    id = Column(Integer, primary_key=True)
    titulo = Column(String(120), nullable=False)
    descricao = Column(String(500))
    tipo = Column(String(10), default="tarefa")  # tarefa, prova ou trabalho
    data_entrega = Column(Date, nullable=False)
    concluida = Column(Boolean, default=False)
    criada_em = Column(DateTime, default=datetime.now)

    materia_id = Column(Integer, ForeignKey("materia.id"), nullable=False)
    materia = relationship("Materia", back_populates="tarefas")


Base.metadata.create_all(engine)
