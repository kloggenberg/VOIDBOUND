"""Launch Sector 03 by default and retain access to the original arena."""

import argparse

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="VOIDBOUND")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--showcase", action="store_true", help="Explore Sector 03 (default)"
    )
    modes.add_argument(
        "--arena", action="store_true", help="Run the original combat prototype"
    )
    if parser.parse_args().arena:
        from voidbound.core.game import run

        run()
    else:
        from voidbound.showcase.bay import explore

        explore()
