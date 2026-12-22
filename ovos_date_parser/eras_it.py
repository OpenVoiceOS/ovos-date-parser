"""Italian era/epoch extraction: "44 a.C.", "500 anni prima del presente".

The surface forms live in ``ovos_date_parser/locale/it/*.voc`` (loaded
through ovos-spec-tools by :func:`ovos_date_parser.eras_scan.
load_era_patterns`): a.C./avanti Cristo/avanti l'era volgare/a.e.v.,
d.C./dopo Cristo/era volgare/e.v. (the Treccani ``a.C.``/``d.C.``
convention plus its secular ``era volgare`` forms), B.P./anni prima del
presente, tempo unix, giorno giuliano, era olocenica/umana, anno mundi,
"nell'anno 12000", and BC-axis secolo/millennio ordinals.

This module contributes only the Italian spelled-number normaliser;
Italian needs no extra guard patterns.  ``era_year_ref.voc``
deliberately only carries "nell'anno"/"l'anno" (and their apostrophe-
stripped "nell anno"/"l anno" variants) rather than bare "nel", since a
bare "nel" would falsely claim ordinary phrasing like "nel 1996".
"""
from functools import lru_cache

from ovos_number_parser import numbers_to_digits

from ovos_date_parser.eras_scan import (EraPatterns, extract_era_date,
                                        load_era_patterns)


@lru_cache(maxsize=None)
def _era_patterns_it() -> EraPatterns:
    return load_era_patterns("it")


def __getattr__(name):
    # The phrase sets load on first use, so importing the package does
    # not compile every language's patterns.
    if name == "ERA_PATTERNS_IT":
        return _era_patterns_it()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def extract_era_date_it(text: str):
    """Extract an era-qualified date from Italian text.

    Thin wrapper binding :data:`ERA_PATTERNS_IT` and the Italian
    spelled-number normaliser to the shared scanner — see
    :func:`ovos_date_parser.eras_scan.extract_era_date` for the contract.
    """
    return extract_era_date(text, _era_patterns_it(),
                            normalize=lambda s: numbers_to_digits(s, "it"))
