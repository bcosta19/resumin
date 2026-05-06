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
resumin                                      # commits de hoje, backend ollama (padrão)
resumin --yesterday                          # commits de ontem
resumin --date 2026-05-01                    # data específica
resumin --model llama3.2:1b                  # modelo específico
```

## Backends

### Ollama (padrão — local, sem envio de dados)

Requer [Ollama](https://ollama.com) instalado e rodando:

```bash
ollama serve
ollama pull llama3.2:1b   # modelo leve (~600 MB)
resumin --today
```

### OpenAI

```bash
pip install "resumin[openai]"
export OPENAI_API_KEY="sk-..."
resumin --today --backend openai                        # gpt-4o-mini (padrão)
resumin --today --backend openai --model gpt-4o
```

### Gemini

```bash
pip install "resumin[gemini]"
export GEMINI_API_KEY="..."
resumin --today --backend gemini                        # gemini-1.5-flash (padrão)
resumin --today --backend gemini --model gemini-1.5-pro
```

## Exemplo de saída

```markdown
# Resumo do dia — 2026-05-06

- Implementada autenticação JWT no endpoint de login
- Corrigido bug de paginação na listagem de usuários
- Adicionados testes unitários para o módulo de pagamentos
```
