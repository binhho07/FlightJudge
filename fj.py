#!/usr/bin/env python3
"""FlightJudge CLI entry point. See `python3 fj.py --help`."""
import sys

if sys.version_info < (3, 9):
    sys.exit("FlightJudge needs Python 3.9+")

from flightjudge.cli import main

if __name__ == "__main__":
    sys.exit(main())
