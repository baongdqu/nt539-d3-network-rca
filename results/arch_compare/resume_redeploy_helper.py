"""Helper vận hành: redeploy lab sạch trước khi resume final, không đổi benchmark."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.lab_exec import lab_redeploy

print("LAB_REDEPLOY_OK", lab_redeploy(), flush=True)
