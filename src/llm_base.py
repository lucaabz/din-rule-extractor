import json
import re
from abc import ABC, abstractmethod

from .models import Rule

EXTRACTION_PROMPT = """Du bist ein Experte für die Analyse von Normen und Standards im Bauwesen.

Analysiere den folgenden Text und extrahiere alle quantitativen normativen Anforderungen (Regeln mit Zahlenwerten).

Für jede Regel extrahiere:
- object: Das spezifische Objekt mit vollem Namen (z.B. "Behinderten-PKW-Stellplatz", "Kleinbus-Stellplatz", "Tür", "Rampe"). Unterscheide verschiedene Objekttypen genau!
- attribute: Die Eigenschaft, die eingeschränkt wird (z.B. "Breite", "Länge", "Höhe", "Neigung")
- operator: Der Vergleichsoperator (">=", "<=", "==", ">", "<")
- value: Der numerische Wert (als Zahl, z.B. 350)
- unit: Die Maßeinheit (z.B. "m", "cm", "%")
- condition: Die Bedingung, unter der die Regel gilt (z.B. "wenn zusätzlich vorgesehen", "bei Länge bis 10 m"). Setze auf null wenn keine Bedingung.
- source: Die Quellenangabe falls vorhanden, sonst "DIN 18040"
- description: Der originale Textabschnitt, der diese spezifische Anforderung beschreibt

WICHTIG:
- Gib NUR valides JSON zurück, keine anderen Texte
- Wenn ein Feld nicht bestimmbar ist, setze es auf null
- Trenne JEDE einzelne Anforderung in eine separate Regel (z.B. Breite und Länge sind 2 separate Regeln)
- Unterscheide verschiedene Objekttypen genau (z.B. "PKW-Stellplatz" vs "Kleinbus-Stellplatz")
- Erfasse Bedingungen wie "wenn", "falls", "bei" im condition-Feld
- Erfinde keine Informationen, die nicht im Text stehen
- Wenn der Text mit "[Kontext: X]" beginnt, ist X der Abschnittsname. Verwende X als Objekt, wenn das Objekt nicht explizit im Text genannt wird (z.B. "[Kontext: Gehwege]" → object: "gehweg")
- Die description soll NICHT den "[Kontext: ...]" Präfix enthalten, nur den eigentlichen Textabschnitt

KONSISTENZ-REGELN:
- Verwende IMMER die Singularform für Objekte (z.B. "Flur" nicht "Flure", "Stellplatz" nicht "Stellplätze", "Verkehrsfläche" nicht "Verkehrsflächen")
- Schreibe Objekte und Attribute kleingeschrieben (z.B. "flur", "breite", "neigung")
- "nicht stärker als X" bedeutet operator "<=" mit Wert X (NIEMALS ">")
- "nicht schwächer als X" oder "mindestens X" bedeutet operator ">=" mit Wert X
- "höchstens X" oder "maximal X" bedeutet operator "<=" mit Wert X
- Extrahiere NUR positive Regeln, keine Negationen oder Umkehrungen
- Objekte sind NUR der Gegenstandstyp selbst (z.B. "erschließungsfläche", "flur", "tür"), Ortsangaben wie "am eingang", "unmittelbar an", "vor dem gebäude" gehören IMMER ins condition-Feld

Beispiel - Text: "PKW-Stellplätze müssen mindestens 350 cm breit und 500 cm lang sein. Wird zusätzlich ein Kleinbus-Stellplatz vorgesehen, muss dieser 750 cm lang sein."
Ergibt 3 Regeln:
[
  {{
    "object": "PKW-Stellplatz",
    "attribute": "Breite",
    "operator": ">=",
    "value": 350,
    "unit": "cm",
    "condition": null,
    "source": "DIN 18040",
    "description": "PKW-Stellplätze müssen mindestens 350 cm breit sein."
  }},
  {{
    "object": "PKW-Stellplatz",
    "attribute": "Länge",
    "operator": ">=",
    "value": 500,
    "unit": "cm",
    "condition": null,
    "source": "DIN 18040",
    "description": "PKW-Stellplätze müssen mindestens 500 cm lang sein."
  }},
  {{
    "object": "Kleinbus-Stellplatz",
    "attribute": "Länge",
    "operator": ">=",
    "value": 750,
    "unit": "cm",
    "condition": "wenn zusätzlich vorgesehen",
    "source": "DIN 18040",
    "description": "Wird zusätzlich ein Kleinbus-Stellplatz vorgesehen, muss dieser 750 cm lang sein."
  }}
]

TEXT ZU ANALYSIEREN:
{text}

JSON-AUSGABE:"""


class LLMClient(ABC):

    @abstractmethod
    def extract_rules(self, text: str) -> list[Rule]:
        pass

    def _build_prompt(self, text: str) -> str:
        return EXTRACTION_PROMPT.format(text=text)

    def _parse_response(self, response_text: str) -> list[Rule]:
        json_match = re.search(r"\[.*\]", response_text, re.DOTALL)
        if not json_match:
            return []

        try:
            rules_data = json.loads(json_match.group())
        except json.JSONDecodeError:
            return []

        rules = []
        for rule_dict in rules_data:
            try:
                rule = Rule(
                    object=rule_dict.get("object"),
                    attribute=rule_dict.get("attribute"),
                    operator=rule_dict.get("operator"),
                    value=rule_dict.get("value"),
                    unit=rule_dict.get("unit"),
                    condition=rule_dict.get("condition"),
                    source=rule_dict.get("source", "DIN 18040"),
                    description=rule_dict.get("description", ""),
                )
                rules.append(rule)
            except Exception:
                continue

        return rules
