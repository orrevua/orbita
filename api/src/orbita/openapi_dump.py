"""Escreve o openapi.json usado pelo Orval (`make openapi`)."""

import json
from pathlib import Path

from orbita.main import app

OUTPUT = Path(__file__).resolve().parents[2] / "openapi.json"


def main() -> None:
    OUTPUT.write_text(json.dumps(app.openapi(), ensure_ascii=False, indent=2) + "\n")
    print(f"openapi escrito em {OUTPUT}")


if __name__ == "__main__":
    main()
