# DIN Rule Extractor

Ein Python-Tool zur automatischen Extraktion von normativen Regeln aus DIN 18040 (Barrierefreies Bauen) in strukturiertes JSON-Format.

**Beispiel:**
> "PKW-Stellplätze müssen mindestens 350 cm breit und 500 cm lang sein."

wird zu:
```json
{
      "object": "pkw-stellplatz",
      "attribute": "breite",
      "operator": ">=",
      "value": 350.0,
      "unit": "cm",
      "condition": null,
      "source": "DIN 18040",
      "description": "Sie müssen mindestens 350 cm breit sein."
    },
    {
      "object": "pkw-stellplatz",
      "attribute": "länge",
      "operator": ">=",
      "value": 500.0,
      "unit": "cm",
      "condition": null,
      "source": "DIN 18040",
      "description": "Sie müssen mindestens 500 cm lang sein."
    }
```

## 🛠️ Technologien

- **Python 3.10+**
- **pymupdf4llm** - PDF zu Markdown Konvertierung
- **Pydantic** - Datenvalidierung
- **Ollama / OpenAI** - LLM-Inferenz

## ✨ Features

- Extraktion quantitativer Regeln mit Werten, Operatoren und Einheiten
- Unterstützt lokale (Ollama) und Cloud (OpenAI) LLM-Backends
- NLP-Vorfilterung reduziert Token-Verbrauch
- Parallele Batch-Verarbeitung
- Automatische Deduplizierung

## 🏗️ Architektur

```
PDF → Markdown → NLP-Filter → LLM-Extraktion → JSON
```

| Schritt | Datei | Beschreibung |
|---------|-------|--------------|
| PDF Parser | `pdf_parser.py` | Konvertiert PDF zu Markdown |
| NLP Filter | `nlp_filter.py` | Filtert Absätze mit Keywords + Maßangaben |
| LLM Extraktion | `llm_*.py` | Extrahiert Regeln via LLM |
| Output | `main.py` | Validiert und speichert als JSON |

## 🚀 Projekt starten

**1. Repository klonen & Dependencies installieren**
```bash
git clone https://github.com/lucaabz/din-rule-extractor.git
cd din-rule-extractor
pip install -r requirements.txt
```

**2. Ausführen**
```bash
python -m src.main <input.pdf> [optionen]
```

## 📖 Nutzung

### Backend-Optionen

**Ollama (Lokal, Kostenlos)**

Läuft lokal mit [Ollama](https://ollama.ai/). Kein API-Key erforderlich.

```bash
# Standard-Modell (llama3.2)
python -m src.main dokument.pdf

# Anderes Modell
python -m src.main dokument.pdf --model mistral
```

**OpenAI (Cloud API)**

API-Key erforderlich. Erstelle eine `.env` Datei:

```bash
cp .env.example .env
# Bearbeite .env: OPENAI_API_KEY=sk-dein-key
```

```bash
# Standard-Modell (gpt-5-mini)
python -m src.main dokument.pdf --backend openai

# Anderes Modell
python -m src.main dokument.pdf --backend openai --model gpt-4o
```

### Argumente

| Argument | Kurz | Standard | Beschreibung |
|----------|------|----------|--------------|
| `input` | - | (erforderlich) | Pfad zur PDF-Datei |
| `--output` | `-o` | `<input>.json` | Output JSON-Pfad |
| `--backend` | `-b` | `ollama` | `ollama` oder `openai` |
| `--model` | `-m` | Backend-abhängig | Modellname |
| `--batch-size` | - | `5` | Absätze pro LLM-Call |

### Beispiele

```bash
# Einfache Nutzung
python -m src.main din18040_sample.pdf

# Eigener Output-Pfad
python -m src.main din18040_sample.pdf -o ergebnis.json

# OpenAI mit GPT-4o
python -m src.main din18040_sample.pdf -b openai -m gpt-4o

# Größere Batches (weniger API-Calls)
python -m src.main din18040_sample.pdf --batch-size 10
```

## 📂 Output-Format

```json
{
  "source_file": "din18040_sample.pdf",
  "rules": [
    {
      "object": "pkw-stellplatz",
      "attribute": "breite",
      "operator": ">=",
      "value": 350.0,
      "unit": "cm",
      "condition": null,
      "source": "DIN 18040",
      "description": "PKW-Stellplätze müssen mindestens 350 cm breit sein."
    }
  ]
}
```

### Regel Schema

| Feld | Beschreibung |
|------|--------------|
| `object` | Objekt auf das die Regel zutrifft (z.B. "tür", "rampe") |
| `attribute` | Eingeschränkte Eigenschaft (z.B. "breite", "neigung") |
| `operator` | Vergleichsoperator: `>=`, `<=`, `==`, `>`, `<` |
| `value` | Numerischer Wert |
| `unit` | Maßeinheit (z.B. "m", "cm", "%") |
| `condition` | Bedingung unter der die Regel gilt (optional) |
| `source` | Quellenreferenz |
| `description` | Originaler Textabschnitt |

## 📁 Projektstruktur

```
src/
├── main.py          # CLI & Pipeline-Orchestrierung
├── pdf_parser.py    # PDF → Markdown
├── nlp_filter.py    # NLP-Vorfilterung
├── llm_base.py      # LLM Basisklasse & Prompt
├── llm_client.py    # LLM Factory
├── llm_ollama.py    # Ollama Implementation
├── llm_openai.py    # OpenAI Implementation
└── models.py        # Pydantic Datenmodelle
```
