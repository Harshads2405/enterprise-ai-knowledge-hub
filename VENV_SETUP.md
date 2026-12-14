# Python 3.11 Virtual Environment

The virtual environment is intentionally not committed or zipped because a venv is
machine-specific and non-portable.

Windows PowerShell:
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip setuptools wheel
    python -m pip install -r requirements-dev.txt

After activation:
    python --version  # must be Python 3.11.x
    python -m pip --version
    python -m pip check

The project supports Python 3.11 only. Create a new virtual environment when
changing Python versions; do not reuse a virtual environment created by Python 3.8.
