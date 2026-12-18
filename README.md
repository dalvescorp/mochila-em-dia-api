# Mochila em Dia - API

API do MVP da sprint **Desenvolvimento Full Stack Básico** (Pós-Graduação em Engenharia de Software, PUC-Rio).

O Mochila em Dia ajuda a família a não perder os prazos da escola. Você cadastra as matérias e, dentro de cada uma, as tarefas, provas e trabalhos com a data de entrega. A API devolve cada tarefa já com os dias que faltam e a situação dela: atrasada, para hoje, no prazo ou concluída.

O front-end fica em outro repositório: [mochila-em-dia-front](https://github.com/dalvescorp/mochila-em-dia-front).

## Tecnologias

- Python 3 e Flask
- flask-openapi3 (documentação Swagger)
- SQLAlchemy com SQLite
- Pydantic (validação dos dados)

## Como executar

É preciso ter o Python 3 instalado (testado com o 3.12). Depois de clonar o repositório, entre na pasta do projeto pelo terminal.

Crie e ative um ambiente virtual:

```
python3 -m venv env
source env/bin/activate
```

No Windows, a ativação é `env\Scripts\activate`.

Instale as dependências:

```
pip install -r requirements.txt
```

Execute a API:

```
flask run --host 0.0.0.0 --port 5000
```

Abra [http://localhost:5000](http://localhost:5000) no navegador para ver a documentação Swagger.

O banco de dados é criado sozinho na primeira execução, em `database/mochila.sqlite3`.

## Rotas

| Método | Rota | O que faz |
| --- | --- | --- |
| POST | `/materia` | Cadastra uma matéria |
| GET | `/materias` | Lista as matérias com a contagem de tarefas |
| PUT | `/materia` | Edita o nome, o professor ou a cor de uma matéria |
| DELETE | `/materia?id=1` | Remove a matéria e as tarefas dela |
| POST | `/tarefa` | Cadastra uma tarefa em uma matéria |
| GET | `/tarefas` | Lista as tarefas por data de entrega (aceita `?materia_id=1`) |
| PUT | `/tarefa` | Edita uma tarefa ou marca como concluída |
| DELETE | `/tarefa?id=1` | Remove uma tarefa |

## Banco de dados

Duas tabelas, com relação de um para muitos: uma matéria tem várias tarefas.

- **materia**: id, nome, professor, cor
- **tarefa**: id, titulo, descricao, tipo, data_entrega, concluida, criada_em, materia_id

## Organização

- `app.py`: as rotas da API
- `model.py`: as tabelas e a conexão com o banco
- `schemas.py`: o formato dos dados que entram e saem
