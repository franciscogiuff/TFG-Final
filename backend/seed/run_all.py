"""
Runs both seeds sequentially. Use from the backend container:
  python seed/run_all.py
"""
import subprocess
import sys
import os

base = os.path.dirname(__file__)

for script in ["seed_neo4j.py", "seed_mysql.py"]:
    path = os.path.join(base, script)
    print(f"\n{'='*50}")
    print(f"Running {script}...")
    print('='*50)
    result = subprocess.run([sys.executable, path], check=False)
    if result.returncode != 0:
        print(f"ERROR: {script} failed with code {result.returncode}")
        sys.exit(result.returncode)

print("\nAll seeds completed successfully.")
