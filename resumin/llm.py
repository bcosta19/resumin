import os
import ollama
from .git import Commit

_PROMPT_TEMPLATE = """\
Você é um assistente que gera resumos de trabalho a partir de commits git.

Abaixo estão os commits feitos em {date}. Para cada commit há a mensagem e os arquivos alterados.

{commits_text}

Gere um resumo do que foi feito nesse dia de trabalho, no mesmo idioma das mensagens de commit. \
Seja objetivo, agrupe tarefas relacionadas e destaque o que foi mais relevante. \
Use tópicos (bullet points). Não mencione hashes de commit."""


def latest_model() -> str:
    models = ollama.list().models
    if not models:
        raise RuntimeError("Nenhum modelo encontrado. Baixe um com: ollama pull llama3.2")
    return sorted(models, key=lambda m: m.modified_at, reverse=True)[0].model


def _module_summary(files: list[str]) -> str:
    """Collapse file list into top-level modules to reduce token noise."""
    if not files:
        return "no files"
    from collections import Counter
    from pathlib import PurePosixPath
    dirs: Counter = Counter()
    roots: list[str] = []
    for f in files:
        parts = PurePosixPath(f).parts
        if len(parts) > 1:
            dirs[parts[0]] += 1
        else:
            roots.append(f)
    parts_list = [f"{d}/ ({n})" for d, n in dirs.most_common()]
    parts_list += roots
    return ", ".join(parts_list)


def _build_prompt(commits: list[Commit], date: str) -> str:
    all_files: set[str] = set()
    for c in commits:
        all_files.update(c.files)

    touched = _module_summary(sorted(all_files))

    commits_text = "\n\n".join(
        f"commit: {c.message}\nchanged: {_module_summary(c.files)}"
        for c in commits
    )
    return _PROMPT_TEMPLATE.format(
        date=date,
        commits_text=f"Modules touched today: {touched}\n\n{commits_text}",
    )


def _summarize_ollama(prompt: str, model: str) -> str:
    response = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
    return response["message"]["content"]


def _summarize_openai(prompt: str, model: str) -> str:
    from openai import OpenAI
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("Defina a variável de ambiente OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content


def _summarize_gemini(prompt: str, model: str) -> str:
    from google import genai
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Defina a variável de ambiente GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(model=model, contents=prompt)
    return response.text


_BACKENDS = {
    "ollama": (_summarize_ollama, "llama3.2:1b"),
    "openai": (_summarize_openai, "gpt-4o-mini"),
    "gemini": (_summarize_gemini, "gemini-2.0-flash"),
}


def summarize(commits: list[Commit], date: str, backend: str = "ollama", model: str | None = None) -> str:
    if backend not in _BACKENDS:
        raise ValueError(f"Backend inválido: {backend}. Opções: {', '.join(_BACKENDS)}")
    fn, default_model = _BACKENDS[backend]
    if backend == "ollama" and model is None:
        model = latest_model()
    return fn(_build_prompt(commits, date), model or default_model)
