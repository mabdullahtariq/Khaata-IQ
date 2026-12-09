from database import initialize_database
from app import RetailIQ
from utils.helpers import log_error
import traceback


def main():
    try:
        initialize_database()

        app = RetailIQ()

        app.mainloop()

    except Exception as e:
        traceback.print_exc()
        log_error("main() startup", e)
        input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()