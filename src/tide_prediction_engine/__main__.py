"""Allow ``python3 -m tide_prediction_engine ...``."""
from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
