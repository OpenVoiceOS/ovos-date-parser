"""Spanish era/epoch extraction: "44 a. C.", "500 años antes del presente".

The surface forms live in ``ovos_date_parser/locale/es/*.voc`` (loaded
through ovos-spec-tools by :func:`ovos_date_parser.eras_scan.
load_era_patterns`): a.C./a. de C./a.e.c./antes de Cristo/antes de
nuestra era, d.C./d. de C./e.c./después de Cristo/de nuestra era (the
RAE/DPD ``a. C.``/``d. C.`` convention, also accepting the unspaced
abbreviations in everyday use), AP/años antes del presente (the
radiocarbon *antes del presente*), tiempo unix, día juliano, era
holocena/humana, anno mundi, "en el año 12000", and BC-axis
siglo/milenio ordinals.

This module contributes only the Spanish spelled-number normaliser;
Spanish needs no extra guard patterns — the ambiguous short forms
("ac", "dc") already only match adjacent to a number via the shared
scanner.
"""
from functools import lru_cache

from ovos_number_parser import numbers_to_digits

from ovos_date_parser.eras_scan import (EraPatterns, extract_era_date,
                                        load_era_patterns)


@lru_cache(maxsize=None)
def _era_patterns_es() -> EraPatterns:
    return load_era_patterns("es")


def __getattr__(name):
    # The phrase sets load on first use, so importing the package does
    # not compile every language's patterns.
    if name == "ERA_PATTERNS_ES":
        return _era_patterns_es()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def extract_era_date_es(text: str):
    """Extract an era-qualified date from Spanish text.

    Thin wrapper binding :data:`ERA_PATTERNS_ES` and the Spanish
    spelled-number normaliser to the shared scanner — see
    :func:`ovos_date_parser.eras_scan.extract_era_date` for the contract.
    """
    return extract_era_date(text, _era_patterns_es(),
                            normalize=lambda s: numbers_to_digits(s, "es"))
