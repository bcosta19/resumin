import ollama
from .git import Commit


def latest_model() -> str:
    models = ollama.list().models
    if not models:
        raise RuntimeError("Nenhum modelo encontrado. Baixe um com: ollama pull llama3.2")
    return sorted(models, key=lambda m: m.modified_at, reverse=True)[0].model

_PROMPT_TEMPLATE = """\
Você é um assistente que gera resumos de trabalho a partir de commits git.

Abaixo estão os commits feitos em {date}. Para cada commit há a mensagem e os arquivos alterados.

{commits_text}

Gere um resumo em português do que foi feito nesse dia de trabalho. \
Seja objetivo, agrupe tarefas relacionadas e destaque o que foi mais relevante. \
Use tópicos (bullet points). Não mencione hashes de commit."""


def summarize(commits: list[Commit], date: str, model: str = "llama3") -> str:
    commits_text = "\n\n".join(
        f"- {c.message}\n  Arquivos: {', '.join(c.files) if c.files else 'nenhum'}"
        for c in commits
    )
    prompt = _PROMPT_TEMPLATE.format(date=date, commits_text=commits_text)
    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    return response["message"]["content"]
