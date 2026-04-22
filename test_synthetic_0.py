"""Test that the native escape function produces correct numeric entities for
double-quote characters, matching the documented and historical output format.
"""
import markupsafe
from markupsafe import Markup
from markupsafe._native import _escape_inner


def test_double_quote_numeric_entity():
    """Double-quote characters must be escaped as ``&#34;`` (numeric entity),
    not as ``&quot;`` (named entity), to remain consistent with the
    established output contract.
    """
    # Temporarily swap in the native implementation to test it directly.
    original = markupsafe._escape_inner
    try:
        markupsafe._escape_inner = _escape_inner
        result = markupsafe.escape('He said "hello"')
        assert result == Markup('He said &#34;hello&#34;')
    finally:
        markupsafe._escape_inner = original
