import re


# Compile the pattern once when this module is imported.
#
# \s+ means:
# match one or more whitespace characters, including spaces, tabs, and
# line breaks.

_WHITESPACE_PATTERN = re.compile(r"\s+")

def normalize_text(text: str) -> str:
    """
    Normalize customer text before rule-based analysis.

    casefold():
        Performs strong case-insensitive normalization. It is more suitable
        for user-entered text than a simple lower() call.

    _WHITESPACE_PATTERN.sub(" ", ...):
        Replaces repeated whitespace with one ordinary space.

    strip():
        Removes whitespace from the beginning and end.
    """
    casefolded_text = text.casefold()

    normalized_text = _WHITESPACE_PATTERN.sub(" ",casefolded_text).strip()
    
    return normalized_text


def contains_phrase(normalized_text: str, phrase: str) -> bool:
    """
    Check whether a complete word or phrase exists in normalized text.

    Word-boundary checks prevent incorrect substring matches.

    Example:
        The billing keyword "card" should match:
            "My card was charged."

        It should not match:
            "My cardigan arrived."
    """

    normalized_phrase = normalize_text(phrase)

    # re.escape treats special regex characters in the phrase as normal text.
    escaped_phrase = re.escape(normalized_phrase)

    # (?<!\w) means the phrase must not be preceded by a word character.
    # (?!\w) means the phrase must not be followed by a word character.
    pattern = rf"(?<!\w){escaped_phrase}(?!\w)"

    return re.search(pattern, normalized_text) is not None