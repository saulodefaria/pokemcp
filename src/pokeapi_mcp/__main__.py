from __future__ import annotations

from .server import mcp


def main() -> None:
    mcp.run()  # Default transport: stdio


if __name__ == "__main__":
    main()


