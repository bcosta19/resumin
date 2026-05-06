import argparse
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from .git import get_commits
from .llm import summarize


def resolve_date(args: argparse.Namespace) -> str:
    if args.date:
        return args.date
    if args.yesterday:
        return (date.today() - timedelta(days=1)).isoformat()
    return date.today().isoformat()


def export_pdf(md_path: Path) -> Path:
    try:
        import markdown
        from weasyprint import HTML
    except ImportError:
        raise RuntimeError(
            "Dependências de PDF não instaladas.\n"
            "Execute: pipx inject resumin 'markdown>=3.6' 'weasyprint>=62.0'"
        )
    html_body = markdown.markdown(md_path.read_text(encoding="utf-8"))
    html = f"<html><body style='font-family:sans-serif;max-width:800px;margin:40px auto'>{html_body}</body></html>"
    pdf_path = md_path.with_suffix(".pdf")
    HTML(string=html).write_pdf(pdf_path)
    return pdf_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Resumo do dia de trabalho via commits git")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--today", action="store_true", default=True, help="Commits de hoje (padrão)")
    group.add_argument("--yesterday", action="store_true", help="Commits de ontem")
    group.add_argument("--date", metavar="YYYY-MM-DD", help="Data específica")
    parser.add_argument("--backend", choices=["ollama", "openai", "gemini"], default="ollama",
                        help="Backend LLM (padrão: ollama)")
    parser.add_argument("--model", default=None, help="Modelo a usar (padrão varia por backend)")
    parser.add_argument("--pdf", action="store_true", help="Gerar PDF e abrir no app padrão")
    args = parser.parse_args()

    target_date = resolve_date(args)

    try:
        commits = get_commits(target_date)
    except Exception as e:
        sys.exit(f"Erro ao ler commits: {e}")

    if not commits:
        sys.exit(f"Nenhum commit encontrado em {target_date}.")

    print(f"Encontrados {len(commits)} commit(s) em {target_date}. Gerando resumo com {args.backend}...")

    try:
        summary = summarize(commits, date=target_date, backend=args.backend, model=args.model)
    except Exception as e:
        sys.exit(f"Erro ao gerar resumo: {e}")

    md_path = Path(f"resumo_{target_date}.md")
    md_path.write_text(f"# Resumo do dia — {target_date}\n\n{summary}\n", encoding="utf-8")
    print(f"Resumo salvo em {md_path}")

    if args.pdf:
        try:
            pdf_path = export_pdf(md_path)
            print(f"PDF salvo em {pdf_path}")
            subprocess.Popen(["xdg-open", str(pdf_path)])
        except Exception as e:
            sys.exit(f"Erro ao gerar PDF: {e}")
