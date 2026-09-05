"""
CI/CD Automated Data Pipeline
-------------------------------
Extract -> Transform -> Load -> Validate
"""
from pipeline.extract import extract
from pipeline.transform import transform
from pipeline.load import load, validate_output


def run(ticker: str = "ACME") -> None:
    print("=" * 50)
    print("  CI/CD AUTOMATED DATA PIPELINE")
    print("=" * 50)

    print("\n[STEP 1] Extracting market data...")
    raw = extract(ticker)

    print("\n[STEP 2] Transforming...")
    enriched = transform(raw)

    print("\n[STEP 3] Loading...")
    load(enriched)

    print("\n[STEP 4] Validating output...")
    if not validate_output():
        raise RuntimeError("Output validation failed: no rows in output database")
    print("[VALIDATE] Output database OK")

    print("\n" + "=" * 50)
    print("  PIPELINE COMPLETE")
    print("=" * 50)


if __name__ == "__main__":
    run()
