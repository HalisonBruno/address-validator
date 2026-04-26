"""
demo.py  –  Address Validator & Cleaner  |  Terminal Demo
Run:  python demo.py
"""

from validator import AddressProcessor


SAMPLE_ADDRESSES = [
    # Valid
    {"street": "742 Evergreen Terrace",    "city": "Springfield",    "state": "IL", "zip_code": "62704"},
    {"street": "1600 Pennsylvania Avenue", "city": "Washington",     "state": "DC", "zip_code": "20500"},
    {"street": "350 Fifth Avenue",         "city": "New York",       "state": "NY", "zip_code": "10118"},
    {"street": "1 Microsoft Way",          "city": "Redmond",        "state": "WA", "zip_code": "98052"},
    {"street": "1600 Amphitheatre Pkwy",   "city": "Mountain View",  "state": "CA", "zip_code": "94043"},
    # Duplicates
    {"street": "742 Evergreen Terrace",    "city": "Springfield",    "state": "IL", "zip_code": "62704"},
    {"street": "1600 Pennsylvania avenue", "city": "Washington",     "state": "DC", "zip_code": "20500"},
    # Invalid — missing number
    {"street": "Main Street",              "city": "Austin",         "state": "TX", "zip_code": "78701"},
    # Invalid — bad ZIP
    {"street": "456 Oak Avenue",           "city": "Los Angeles",    "state": "CA", "zip_code": "ABCDE"},
    # Invalid — intersection
    {"street": "Main St & Oak Ave",        "city": "Dallas",         "state": "TX", "zip_code": "75201"},
    # Invalid — unknown state
    {"street": "99 Harbor Drive",          "city": "Sydney",         "state": "NS", "zip_code": "2000"},
    # Full name state (auto-converted)
    {"street": "500 Oracle Pkwy",          "city": "Redwood City",   "state": "california", "zip_code": "94065"},
]


def print_section(title):
    print(f"\n{'─' * 62}")
    print(f"  {title}")
    print(f"{'─' * 62}")


def run_demo():
    print("\n" + "=" * 62)
    print("  ADDRESS VALIDATOR & CLEANER  –  Terminal Demo")
    print("=" * 62)

    print_section("Step 1 / 2  –  Running validation (no state filter)")
    processor = AddressProcessor()
    output    = processor.process(SAMPLE_ADDRESSES)

    print_section("Step 2 / 2  –  Results")
    print(f"\n  {'STATUS':<11} {'CLEANED ADDRESS':<48} {'ISSUES'}")
    print("  " + "-" * 80)

    icons = {"valid": "✔", "invalid": "✘", "duplicate": "⊘"}

    for r in output["results"]:
        is_dup = "Duplicate removed" in r.issues
        status = "duplicate" if is_dup else r.status
        icon   = icons.get(status, "?")
        issues = "; ".join(i for i in r.issues if i != "Duplicate removed") if r.issues else ""
        cleaned = r.cleaned[:46] if r.cleaned else r.original[:46]
        print(f"  {icon} {status:<9} {cleaned:<48} {issues}")

    print(f"""
  ┌─────────────────────────────┐
  │  Total processed : {output['total']:<9}│
  │  Valid           : {output['valid']:<9}│
  │  Invalid         : {output['invalid']:<9}│
  │  Duplicates      : {output['duplicates']:<9}│
  └─────────────────────────────┘""")

    print_section("State filter demo  –  California only")
    ca_processor = AddressProcessor(state_filter="CA")
    ca_output    = ca_processor.process(SAMPLE_ADDRESSES)
    ca_valid     = [r for r in ca_output["results"] if r.is_valid]
    print(f"\n  {len(ca_valid)} valid California address(es):")
    for r in ca_valid:
        print(f"  ✔  {r.cleaned}")

    print("\n" + "=" * 62)
    print("  Demo complete. Run  python app.py  for the web interface.")
    print("=" * 62 + "\n")


if __name__ == "__main__":
    run_demo()
