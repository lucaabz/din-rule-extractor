"""Pydantic models for normative rule extraction."""

from pydantic import BaseModel


class Rule(BaseModel):
    """A single normative requirement extracted from the document."""

    object: str | None = None       # What the rule applies to (e.g., "Tür", "Flur")
    attribute: str | None = None    # Property being constrained (e.g., "Breite", "Höhe")
    operator: str | None = None     # Comparison operator (e.g., ">=", "<=", "==")
    value: float | None = None      # Numeric value (e.g., 0.90)
    unit: str | None = None         # Unit of measurement (e.g., "m", "cm", "%")
    condition: str | None = None    # Condition under which rule applies (e.g., "wenn zusätzlich vorgesehen")
    source: str                     # Source document (e.g., "DIN 18040-1")
    description: str                # Original text fragment


class ExtractionResult(BaseModel):
    """Result of rule extraction from a document."""

    source_file: str        # Input file name
    rules: list[Rule]       # Extracted rules
