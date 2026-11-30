"""RESQBOT V8 application entry point."""
from resqbot.services.logging_service import configure_logging
from resqbot.ui.app import App
def main():
    configure_logging()
    App().run()
if __name__=="__main__": main()
