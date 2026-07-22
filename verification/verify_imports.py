import sys
import os

print("=== Import Verification ===")
print("Python Executable:", sys.executable)

try:
    import numpy
    print("[OK] Numpy Version:", numpy.__version__)
except ImportError:
    print("[FAIL] Numpy could not be imported.")

try:
    import sqlalchemy
    print("[OK] SQLAlchemy Version:", sqlalchemy.__version__)
except ImportError:
    print("[FAIL] SQLAlchemy could not be imported.")

try:
    import fastapi
    print("[OK] FastAPI Version:", fastapi.__version__)
except ImportError:
    print("[FAIL] FastAPI could not be imported.")

# Verify done
