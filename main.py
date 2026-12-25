"""Launch the current game or the standalone industrial art prototype."""

import argparse

from voidbound.core.game import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="VOIDBOUND")
    parser.add_argument(
        "--showcase", action="store_true", help="Explore the industrial bay"
    )
    if parser.parse_args().showcase:
        from voidbound.showcase.bay import explore

        explore()
    else:
        run()
