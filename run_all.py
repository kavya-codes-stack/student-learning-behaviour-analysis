"""One command to run everything:  python run_all.py
Optional: python run_all.py --data data/my_real_sessions.csv
"""
import argparse, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--data", default=str(ROOT / "data" / "sample_sessions.csv"))
a = ap.parse_args()

if not Path(a.data).exists():
    subprocess.run([sys.executable, str(ROOT / "src" / "generate_sample_data.py")], check=True)
subprocess.run([sys.executable, str(ROOT / "src" / "analysis.py"), "--data", a.data], check=True)
subprocess.run([sys.executable, str(ROOT / "src" / "parent_reports.py"), "--data", a.data], check=True)
print("\nAll done. Check the outputs/ folder.")
