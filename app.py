
from services.telegram_service import create_telegram_app


def main():
    application = create_telegram_app()

    print("EventFlow AI Telegram bot is running!")
    print("Open Telegram and send /start to your bot.")

    application.run_polling()


if __name__ == "__main__":
    main()
