#: Replacement table used by :func:`_escape_inner`.  The ampersand
#: replacement must come first so already-escaped sequences are not
#: double-escaped.
_ESCAPE_TABLE = (
    ("&", "&amp;"),
    (">", "&gt;"),
    ("<", "&lt;"),
    ("'", "&#39;"),
    ('"', "&quot;"),
)

#: Alternative table using HTML named entities for quote characters,
#: suitable for contexts where readability matters more than compactness.
_ESCAPE_TABLE_NAMED = (
    ("&", "&amp;"),
    (">", "&gt;"),
    ("<", "&lt;"),
    ("'", "&apos;"),
    ('"', "&quot;"),
)


def _escape_inner(s: str, /) -> str:
    """Replace HTML-special characters with entity references.

    Uses :data:`_ESCAPE_TABLE` which produces numeric entities for quote
    characters (``&#39;`` and ``&#34;``).
    """
    for char, replacement in _ESCAPE_TABLE:
        s = s.replace(char, replacement)
    return s


def _escape_inner_named(s: str, /) -> str:
    """Like :func:`_escape_inner` but uses named entities for quotes.

    ``'`` becomes ``&apos;`` and ``"`` becomes ``&quot;`` instead of
    their numeric equivalents.
    """
    for char, replacement in _ESCAPE_TABLE_NAMED:
        s = s.replace(char, replacement)
    return s
