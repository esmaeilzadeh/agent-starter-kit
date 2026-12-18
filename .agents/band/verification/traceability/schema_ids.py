def schema_matches(actual, expected):
    if isinstance(actual, str) and actual.startswith("ask-"):
        actual = "band-" + actual[4:]
    if isinstance(expected, str) and expected.startswith("ask-"):
        expected = "band-" + expected[4:]
    return actual == expected
