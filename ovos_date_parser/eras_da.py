"""Danish era/epoch extraction: "44 f.Kr.", "2000 år før nu".

The surface forms live in ``ovos_date_parser/locale/da/*.voc`` (loaded
through ovos-spec-tools by :func:`ovos_date_parser.eras_scan.
load_era_patterns`): f.Kr./før Kristus/før vor tidsregning, e.Kr./efter
Kristus/efter vor tidsregning, anno, år før nu/BP, unixtid, juliansk dag,
anno mundi and "i året 12000". The BC-axis "3. århundrede f.Kr." ordinals
use chronologia's Danish ``unit_century``/``unit_millennium`` and its
``ordinal_suffixes`` (a literal dot, the same convention as German).

Holocene-era phrasing is not shipped: there is no established Danish form
to cite, and a missing phrase set just disables that form.

This module contributes only the Danish spelled-number normaliser.
"""
from functools import lru_cache

from ovos_number_parser import numbers_to_digits

from ovos_date_parser.eras_scan import (EraPatterns, extract_era_date,
                                        load_era_patterns)


@lru_cache(maxsize=None)
def _era_patterns_da() -> EraPatterns:
    return load_era_patterns("da")


def __getattr__(name):
    # The phrase sets load on first use, so importing the package does
    # not compile every language's patterns.
    if name == "ERA_PATTERNS_DA":
        return _era_patterns_da()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def extract_era_date_da(text: str):
    """Extract an era-qualified date from Danish text.

    Thin wrapper binding :data:`ERA_PATTERNS_DA` and the Danish
    spelled-number normaliser to the shared scanner — see
    :func:`ovos_date_parser.eras_scan.extract_era_date` for the contract.
    """
    return extract_era_date(text, _era_patterns_da(),
                            normalize=lambda s: numbers_to_digits(s, "da"))
