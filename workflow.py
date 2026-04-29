"""Run discovery and send in one shot. Suitable for cron / GitHub Actions."""
from dotenv import load_dotenv

from discover import discover
from send import send_pending


def main() -> None:
    load_dotenv()
    discover()
    send_pending()


if __name__ == "__main__":
    main()
