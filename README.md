# ✅ address-validator

> Validate, clean, normalise, and deduplicate US address lists — with a web interface, CLI demo, and Python API.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=flat&logo=flask&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)

Validates addresses against US state codes, ZIP format, and street structure rules. Cleans and normalises casing, abbreviations, and accents. Removes duplicates automatically. Optional state filter (e.g. California only).

---

## 🖥️ Web Interface

![Demo screenshot](screenshot.png)

---

## 🚀 Quick Start

### 1 — Clone and install

```bash
git clone https://github.com/HalisonBruno/address-validator.git
cd address-validator
pip install -r requirements.txt
```

### 2 — Run the web interface

```bash
python app.py
```

Open **http://localhost:5001**, paste your addresses (one per line), optionally set a state filter, and click **Validate Addresses**.

### 3 — Or run the terminal demo

```bash
python demo.py
```

Validates 12 sample addresses and shows valid, invalid, and duplicate results in the terminal.

---

## 🐍 Python API

```python
from validator import AddressProcessor

addresses = [
    {"street": "742 Evergreen Terrace", "city": "Springfield", "state": "IL", "zip_code": "62704"},
    {"street": "350 Fifth Avenue",      "city": "New York",    "state": "NY", "zip_code": "10118"},
    {"street": "742 Evergreen Terrace", "city": "Springfield", "state": "IL", "zip_code": "62704"},  # duplicate
]

processor = AddressProcessor(state_filter="IL")  # optional
output    = processor.process(addresses)

print(output["valid"])       # 1
print(output["duplicates"])  # 1

for r in output["results"]:
    print(r.cleaned, "→", r.status, r.issues)
```

---

## 🔍 Validation Rules

| Rule | Description |
|------|-------------|
| Street number | Must start with a number |
| Street length | Minimum 8 characters |
| Intersection check | Rejects "Main St & Oak Ave" style |
| State code | Must be a valid 2-letter US state code |
| State filter | Optional — rejects addresses outside the target state |
| ZIP code | Must match `12345` or `12345-6789` format |
| Deduplication | Exact duplicates (after cleaning) are flagged and removed |

---

## 🧹 Cleaning Applied

- Title case on street and city
- Abbreviates street types: `Avenue → Ave`, `Boulevard → Blvd`, etc.
- Converts full state names: `california → CA`
- Removes accents and normalises whitespace

---

## 🧪 Tests

```bash
python tests.py
```

16 tests, all passing.

---

## 📦 Project Structure

```
address-validator/
├── app.py          # Web interface (Flask)
├── validator.py    # Core validation logic
├── demo.py         # Terminal demo
├── tests.py        # Unit tests
├── requirements.txt
└── README.md
```

---

## License

MIT
