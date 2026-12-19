# Compatibility shim: prefer `python -m monkeytyper_cli`.
from monkeytyper_cli.main import app

if __name__ == "__main__":
    app()
