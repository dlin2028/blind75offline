"""Deterministic test cases added to submissions after the catalog examples."""

from .array_cases import CASES as ARRAY_CASES
from .graph_cases import CASES as GRAPH_CASES
from .string_cases import CASES as STRING_CASES


SUITES = {**ARRAY_CASES, **GRAPH_CASES, **STRING_CASES}
