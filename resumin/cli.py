import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

from .git import get_commits
from .llm import summarize, latest_model


def resolve_date(args: argparse.Namespace) -> str:
    if args.date:
        return args.date
    if args.yesterday:
        return (date.today() - timedelta(days=1)).isoformat()
    return date.today().isoformat()


def main() -> None:
    parser = argparse.ArgumentParser(description="Resumo do dia de trabalho via commits git + Ollama")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--today", action="store_true", default=True, help="Commits de hoje (padrão)")
    group.add_argument("--yesterday", action="store_true", help="Commits de ontem")
    group.add_argument("--date", metavar="YYYY-MM-DD", help="Data específica")
    parser.add_argument("--model", default=None, help="Modelo Ollama (padrão: mais recente instalado)")
    args = parser.parse_args()

    target_date = resolve_date(args)

    try:
        commits = get_commits(target_date)
    except Exception as e:
        sys.exit(f"Erro ao ler commits: {e}")

    if not commits:
        sys.exit(f"Nenhum commit encontrado em {target_date}.")

    print(f"Encontrados {len(commits)} commit(s) em {target_date}. Gerando resumo...")

    try:
        model = args.model or latest_model()
    except Exception as e:
        sys.exit(f"Erro ao detectar modelo Ollama: {e}")

    print(f"Usando modelo: {model}")

    try:
        summary = summarize(commits, date=target_date, model=model)
    except Exception as e:
        sys.exit(f"Erro ao chamar Ollama: {e}\nVerifique se o Ollama está rodando: ollama serve")

    output = Path(f"resumo_{target_date}.md")
    output.write_text(f"# Resumo do dia — {target_date}\n\n{summary}\n", encoding="utf-8")
    print(f"Resumo salvo em {output}")
