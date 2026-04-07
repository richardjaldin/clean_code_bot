"""
Example *after* output style for The Clean Code Bot (illustrative).

This file is a hand-written stand-in for what the tool might return once Groq
has applied SOLID-oriented refactoring and documentation. Run the CLI against
`order_processor_before.py` to generate a live version:

    export GROQ_API_KEY=...
    python clean_code_bot.py ../examples/order_processor_before.py --code-only
"""

from __future__ import annotations

from typing import Any, Mapping, MutableMapping, Sequence


def compute_order_total(
    order_lines: Sequence[Mapping[str, Any]],
    catalog: Mapping[str, float],
) -> float:
    """
    Compute the monetary total for a sequence of order lines using unit prices
    from ``catalog``.

    A 10% discount is applied when the pre-discount subtotal strictly exceeds
    100 (same rule as the original implementation).

    Args:
        order_lines: Each item must provide ``sku`` (str) and ``q`` (int, quantity).
        catalog: Maps SKU strings to unit price (float).

    Returns:
        Final total after optional discount.

    Raises:
        KeyError: If a line references a SKU missing from ``catalog``.
    """
    subtotal = 0.0
    for line in order_lines:
        sku = line["sku"]
        quantity = int(line["q"])
        unit_price = float(catalog[sku])
        subtotal += quantity * unit_price

    if subtotal > 100:
        return subtotal * 0.9
    return subtotal


def run_order_pipeline(data: MutableMapping[str, Any]) -> float:
    """
    Execute the order pricing pipeline for a payload shaped like the legacy API.

    Args:
        data: Mapping containing ``order`` (lines) and ``catalog`` (sku → price).

    Returns:
        Priced order total.
    """
    order_lines = data["order"]
    catalog = data["catalog"]
    return compute_order_total(order_lines, catalog)
