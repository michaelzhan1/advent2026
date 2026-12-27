from pathlib import Path


def read_input(caller_file: str, filename: str = "input.txt") -> str:
    return (
        (Path(caller_file).resolve().parent / filename)
        .read_text(encoding="utf-8")
        .strip()
    )


def read_lines(caller_file: str, filename: str = "input.txt") -> list[str]:
    return read_input(caller_file, filename).splitlines()
