"""Read renamed wire schemas while accepting the previous AskIt identifiers."""


def schema_matches(actual, expected):
    if isinstance(actual, str) and actual.startswith("ask-"):
        actual = "band-" + actual[4:]
    if isinstance(expected, str) and expected.startswith("ask-"):
        expected = "band-" + expected[4:]
    return actual == expected


def schema_in(actual, expected):
    return any(schema_matches(actual, candidate) for candidate in expected)
