# ReqRes API Test Automation

## Prerequisites
- Python 3.11+
- A free [ReqRes](https://reqres.in) account with an API key and Project ID

## Setup

### 1. Clone the repository
```bash
git clone https://github.com<your-username>/<your-repo-name>.git```

### 2. Install dependencies

**Option A: Using `uv`**
```bash
uv sync
```

**Option B: Using standard `pip` + `venv`**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e .
```

## Running Tests
# With activated venv
python -m pytest
```