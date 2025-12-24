# Instruções para agentes (AI)

## Objetivo do repositório ✅
- Aplicação pequena com duas áreas principais:
  - **OCR / Leitura de documentos**: frontend (HTML `templates/index.html`) + backend Flask (`app.py`) que recebe um arquivo (PDF/Imagem) e retorna o texto extraído.
  - **Coleta de mercado (agent)**: `main.py` contém um coletor assíncrono (opcional) usando `yfinance` que persiste dados em SQLite; expõe endpoints FastAPI *se* `fastapi` estiver instalado.

## Arquitetura & pontos-chave 🔧
- `app.py` (Flask)
  - GET `/` → serve `templates/index.html` (UI).
  - POST `/ler_documento` → aceita FormData `file` e retorna JSON: `{ mensagem, nome_arquivo, texto_bruto }` ou `{ erro }`.
  - Processamento: PDFs via `pdf2image.convert_from_bytes()` (carrega em memória), imagens via `Pillow.Image.open()`.
  - OCR: `pytesseract.image_to_string(..., lang='por')` (PT-BR esperado).
- `main.py` (agent / FastAPI)
  - Configurável por ENV: `DB_NAME` (SQLite), `TICKER_ALVO`, `INTERVALO_LOOP` (segundos).
  - Usa `yfinance` para pegar preços e salvar em SQLite (`salvar_dados` / `init_db`).
  - Quando `fastapi` instalado, cria endpoints: `/` (status), `/dados` (últimos registros), `/controle/iniciar`, `/controle/parar`.
  - Startup event inicia o loop `data_collection_loop()` com `asyncio.create_task()`.

## Dependências importantes (incl. sistema) ⚠️
- Python (ver `requirements.txt`): `flask`, `pillow`, `pytesseract`, `pdf2image`, `yfinance`, `fastapi`, `uvicorn`, etc.
- System packages (críticos para OCR/PDF):
  - Linux/Ubuntu: `sudo apt install tesseract-ocr libtesseract-dev poppler-utils`
  - macOS (brew): `brew install tesseract poppler`
- Nota: `convert_from_bytes()` carrega imagens do PDF na memória — cuidado com PDFs grandes (pode travar/usar muita memória).

## Comandos de desenvolvedor (rápido) ▶️
- Rodar a interface + OCR (Flask):
  - `python app.py` → http://0.0.0.0:5000/
- Rodar a API de coleta (FastAPI) se as dependências estiverem instaladas:
  - `uvicorn main:app --host 0.0.0.0 --port 8000`
- Teste rápido via curl:
  - `curl -F "file=@/caminho/exemplo.pdf" http://localhost:5000/ler_documento`
  - Resposta esperada (200): `{ "mensagem": "Leitura concluída com sucesso", "nome_arquivo": "exemplo.pdf", "texto_bruto": "..." }`

## Padrões e convenções específicas do projeto 📌
- Idioma: mensagens/strings em **Português** — mantenha consistência ao alterar textos de API/UI.
- Chave de upload: `file` (FormData). Frontend espera `texto_bruto` em `response.json()`.
- Erros são atualmente logados via `print()` no terminal; preferível usar logger ao introduzir mudanças significativas.
- `main.py` tenta ser resiliente: permite rodar `init_db()` mesmo sem FastAPI instalado (boa para scripts/local development).

## Pontos de atenção para agentes AI 🤖
- Antes de rodar `/ler_documento`, confirme que **tesseract** e **poppler** estão instalados no ambiente (ver seção de sistema).
- Ao alterar o endpoint `/ler_documento`, atualize `templates/index.html` e inclua/atualize um teste de integração (pytest) que faz POST do arquivo e checa as chaves `mensagem`/`texto_bruto`.
- Ao modificar `main.py`, documente ENV vars (`DB_NAME`, `TICKER_ALVO`, `INTERVALO_LOOP`) e cuide para não iniciar múltiplas tasks duplicadas no ambiente de produção.
- Use exemplos concretos: alterar a resposta JSON, por exemplo, requer atualizar o frontend que lê `data.texto_bruto`.

## Recomendações rápidas de contribuição ✅
- Atualize `requirements.txt` quando adicionar dependências Python.
- Adicione um teste mínimo com `pytest` que faz POST de um PDF de exemplo para `/ler_documento` e verifica uma substring esperada em `texto_bruto`.
- Documente decisões de arquitetura (remover Flask ou FastAPI, ou unificar) no `README.md` antes de migrar.

---

Se quiser, eu aplico as mudanças sugeridas (atualizar `requirements.txt` e adicionar um teste `pytest` para `/ler_documento`). Deseja que eu faça isso agora?