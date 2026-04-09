# main.py
import argparse
from fastapi import FastAPI
from services.logger import configure_logging, get_logger

configure_logging()
logger = get_logger(__name__)

app = FastAPI()


def run_cli():
    from core.assistant import Assistant
    from voice.stt import listen
    assistant = Assistant()
    logger.info("FRIDAY assistant started in CLI mode")

    while True:
        query = listen()

        if not query:
            logger.warning("No query captured from speech input")
            continue

        logger.info("User query captured")
        logger.debug("Raw user query: %s", query)
        print("User:", query)

        if "exit" in query.lower():
            logger.info("Exit command detected. Stopping assistant loop.")
            break

        try:
            response = assistant.handle_query(query)
        except Exception:
            logger.fatal("Unhandled error while processing query", exc_info=True)
            response = "Something went wrong while processing your request."

        print("Assistant:", response)


def main():
    parser = argparse.ArgumentParser(description="FRIDAY AI assistant")
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run terminal mode instead of the desktop UI",
    )
    args = parser.parse_args()

    if args.cli:
        run_cli()
        return

    logger.info("Starting FRIDAY in UI mode")
    try:
        from ui.webview import run_ui
    except ModuleNotFoundError as exc:
        if exc.name in {"tkinter", "_tkinter"}:
            logger.warning(
                "Tkinter is not available in this Python build; falling back to CLI mode"
            )
            print("UI unavailable (Tkinter missing). Falling back to CLI mode.")
            run_cli()
            return
        raise

    run_ui()


if __name__ == "__main__":
    main()
