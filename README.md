# resumin

Extrai commits de um repositório git em um dia de trabalho e gera um resumo em Markdown usando uma LLM local via [Ollama](https://ollama.com).

## Requisitos

- Python 3.10+
- [Ollama](https://ollama.com) instalado e rodando (`ollama serve`)
- Um modelo baixado, ex: `ollama pull llama3`

## Instalação

```bash
pip install -e .
```

## Uso

Execute dentro de qualquer repositório git:

```bash
resumin                          # commits de hoje (padrão)
resumin --yesterday              # commits de ontem
resumin --date 2026-05-01        # data específica
resumin --model llama3.2         # modelo Ollama diferente (padrão: llama3)
```

O arquivo `resumo_YYYY-MM-DD.md` é gerado no diretório atual.

## Exemplo de saída

```markdown
# Resumo do dia — 2026-05-06

- Implementada autenticação JWT no endpoint de login
- Corrigido bug de paginação na listagem de usuários
- Adicionados testes unitários para o módulo de pagamentos
```
