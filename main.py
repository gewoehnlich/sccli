import asyncio
import sys

from core.di import Di
from exceptions.config import ConfigError
from ui.app import App


async def main() -> int:
    try:
        di: Di = Di()
        di.wire(
            packages=[
                "ui",
                "actions",
                "repositories",
                "soundcloud",
                "core",
                "players",
            ],
        )

        await asyncio.to_thread(di.database().run_migrations)

        await App().run_async()
    except ConfigError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(), debug=True))
