#!/usr/bin/env python3
"""Entry point: starts the FastAPI server."""
import os
import sys
import subprocess
from pathlib import Path


def main():
    os.chdir(Path(__file__).resolve().parent)

    # Ensure frontend is built
    frontend_dir = Path("frontend")
    if not (frontend_dir / "dist").exists():
        print("[start] Building frontend...")
        subprocess.run(
            ["npm", "install", "--no-audit", "--no-fund"],
            cwd=str(frontend_dir),
            check=True,
        )
        subprocess.run(
            ["npm", "run", "build"],
            cwd=str(frontend_dir),
            check=True,
        )
        print("[start] Frontend built.")
    else:
        print("[start] Using existing frontend build.")

    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )


if __name__ == "__main__":
    main()
