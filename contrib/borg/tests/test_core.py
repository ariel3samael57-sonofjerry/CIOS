from test_core import *

def test_core():
    # Test the core parser
    assert core.parse_file("hello_world.txt", "utf-8") == {"hello": ["world"], "world": ["hello"]}
    assert core.parse_file("hello_world.txt", "ascii") == {"hello": ["world"], "world": ["hello"]}
    assert core.parse_file("hello_world.txt", "ascii_with_whitespace") == {"hello": ["world"], "world": ["hello"]}

    # Test the core interpreter
    assert core.run("hello_world.py") == ["hello", "world"]
    assert core.run("hello_world.py", "ascii") == ["hello", "world"]
    assert core.run("hello_world.py", "ascii_with_whitespace") == ["hello", "world"]

    # Test the core CLI
    assert core.run("hello_world_cli.py") == ["hello", "world"]
    assert core.run("hello_world_cli.py", "ascii") == ["hello", "world"]
    assert core.run("hello_world_cli.py", "ascii_with_whitespace") == ["hello", "world"]

    # Test the core code
    assert core.parse_file("hello_world_code.py", "utf-8") == {"hello": ["world"], "world": ["hello"]}
    assert core.parse_file("hello_world_code.py", "ascii") == {"hello": ["world"], "world": ["hello"]}
    assert core.parse_file("hello_world_code.py", "ascii_with_whitespace") == {"hello": ["world"], "world": ["hello"]}

if __name__ == "__main__":
    test_core()
