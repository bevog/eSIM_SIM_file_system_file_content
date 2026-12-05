"""Re-export UICC naming helpers from the combined inspector package."""
import sys
from pathlib import Path

_INS = Path(__file__).resolve().parents[1] / "inspector" / "src"
if str(_INS) not in sys.path:
    sys.path.insert(0, str(_INS))
from uicc_names import *  # noqa: F401,F403
