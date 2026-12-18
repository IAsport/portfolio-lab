"""Run from the root of the study."""
import argparse

from .data import load
from .study import study


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["reproduce", "verify"])
    command = parser.parse_args().command
    data = load()
    from .publish import render, verify
    outputs = study(data)
    if command == "reproduce":
        render(outputs)
        print("Generated README, figures, results and report")
    else:
        verify(outputs)


if __name__ == "__main__":
    main()
