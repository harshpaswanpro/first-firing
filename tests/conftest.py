from pathlib import Path

import pytest

from firing import report, sales

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def root():
    return ROOT


@pytest.fixture(scope="session")
def cfg():
    return report.config(ROOT)


@pytest.fixture(scope="session")
def goods():
    return sales.load(ROOT / "data" / "sales.csv.gz")


@pytest.fixture(scope="session")
def fresh():
    return report.summary(ROOT)
