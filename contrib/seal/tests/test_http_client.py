import pytest


def test_build_request_line():
    """
    Verify that the request line builder produces the correct HTTP/1.1 request line.
    """
    try:
        from contrib.seal.http_client import build_request_line
    except ImportError:
        pytest.skip("build_request_line not implemented in contrib.seal.http_client")
    # Simple GET request
    line = build_request_line("GET", "/", "HTTP/1.1")
    assert line == "GET / HTTP/1.1\r\n"


def test_format_headers():
    """
    Verify that the header formatter correctly serialises a dict of headers.
    """
    try:
        from contrib.seal.http_client import format_headers
    except ImportError:
        pytest.skip("format_headers not implemented in contrib.seal.http_client")
    headers = {"Host": "example.com", "User-Agent": "test"}
    formatted = format_headers(headers)
    # Order of dict iteration is deterministic in Python 3.7+
    expected = "Host: example.com\r\nUser-Agent: test\r\n\r\n"
    assert formatted == expected
```
