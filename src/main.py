"""CLI entry point for the DIN Rule Extractor."""

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .llm_client import create_llm_client
from .models import ExtractionResult, Rule
from .nlp_filter import filter_normative_sentences
from .pdf_parser import parse_pdf


def deduplicate_rules(rules: list[Rule]) -> list[Rule]:
    """Remove duplicate rules based on description (same text = same rule)."""
    seen = set()
    unique = []
    for rule in rules:
        # Use description as primary key - same description means same rule
        # even if LLM extracted different object names
        key = (
            (rule.description or "").lower(),
            (rule.attribute or "").lower(),
            rule.operator,
            rule.value,
            rule.unit,
        )
        if key not in seen:
            seen.add(key)
            unique.append(rule)
    return unique


def batch_paragraphs(paragraphs: list[str], batch_size: int = 5) -> list[str]:
    """Combine paragraphs into batches to reduce API calls."""
    batches = []
    for i in range(0, len(paragraphs), batch_size):
        batch = paragraphs[i:i + batch_size]
        # Join with separator so LLM can distinguish paragraphs
        combined = "\n\n---\n\n".join(batch)
        batches.append(combined)
    return batches


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Extract normative rules from PDF documents."
    )
    parser.add_argument("input", type=str, help="Input PDF file path")
    parser.add_argument(
        "--output", "-o", type=str, help="Output JSON file path (default: same as input)"
    )
    parser.add_argument(
        "--backend", "-b", type=str, default="ollama",
        choices=["ollama", "openai"],
        help="LLM backend to use (default: ollama)"
    )
    parser.add_argument(
        "--model", "-m", type=str, default=None,
        help="LLM model (default: llama3.2 for ollama, gpt-5-mini for openai)"
    )
    parser.add_argument(
        "--batch-size", type=int, default=5,
        help="Number of paragraphs to process per LLM call (default: 5)"
    )
    args = parser.parse_args()

    input_path = Path(args.input)

    # Determine output path
    if args.output:
        output_path = Path(args.output)
    else:
        output_path = input_path.with_suffix(".json")

    print(f"Processing: {input_path}")

    # Step 1: Parse PDF
    try:
        markdown_text = parse_pdf(input_path)
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    # Step 2: Pre-filter normative sentences
    candidates = filter_normative_sentences(markdown_text)

    if not candidates:
        print("Warning: No normative content found in document.")
        result = ExtractionResult(source_file=input_path.name, rules=[])
    else:
        # Step 3: Extract rules using LLM (parallel batches)
        batches = batch_paragraphs(candidates, args.batch_size)
        llm_client = create_llm_client(backend=args.backend, model=args.model)

        all_rules = []
        with ThreadPoolExecutor(max_workers=len(batches)) as executor:
            futures = [executor.submit(llm_client.extract_rules, batch) for batch in batches]
            for future in futures:
                rules = future.result()
                all_rules.extend(rules)

        all_rules = deduplicate_rules(all_rules)
        result = ExtractionResult(source_file=input_path.name, rules=all_rules)

    # Step 4: Write output
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result.model_dump(), f, ensure_ascii=False, indent=2)

    print(f"Output saved to: {output_path}")


if __name__ == "__main__":
    main()
