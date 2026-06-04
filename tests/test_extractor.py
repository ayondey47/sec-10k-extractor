import json
import os
import pytest
from src.extractor import extract_metrics, AnnualMetrics

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


@pytest.fixture
def sample_facts():
    with open(os.path.join(DATA_DIR, "sample_facts.json")) as f:
        return json.load(f)


class TestExtractMetrics:
    def test_returns_list(self, sample_facts):
        result = extract_metrics(sample_facts)
        assert isinstance(result, list)

    def test_three_years(self, sample_facts):
        result = extract_metrics(sample_facts)
        assert len(result) == 3

    def test_annual_metrics_type(self, sample_facts):
        result = extract_metrics(sample_facts)
        assert all(isinstance(m, AnnualMetrics) for m in result)

    def test_years_sorted(self, sample_facts):
        result = extract_metrics(sample_facts)
        years = [m.fiscal_year for m in result]
        assert years == sorted(years)

    def test_correct_years(self, sample_facts):
        result = extract_metrics(sample_facts)
        years = [m.fiscal_year for m in result]
        assert 2021 in years
        assert 2022 in years
        assert 2023 in years

    def test_revenue_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2023 = next(m for m in result if m.fiscal_year == 2023)
        assert m2023.revenue == 1_400_000_000

    def test_net_income_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2023 = next(m for m in result if m.fiscal_year == 2023)
        assert m2023.net_income == 210_000_000

    def test_eps_basic_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2022 = next(m for m in result if m.fiscal_year == 2022)
        assert m2022.eps_basic == pytest.approx(4.20)

    def test_total_assets_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2021 = next(m for m in result if m.fiscal_year == 2021)
        assert m2021.total_assets == 2_000_000_000

    def test_stockholders_equity_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2022 = next(m for m in result if m.fiscal_year == 2022)
        assert m2022.stockholders_equity == 1_000_000_000

    def test_long_term_debt_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2023 = next(m for m in result if m.fiscal_year == 2023)
        assert m2023.long_term_debt == 700_000_000

    def test_operating_cash_flow_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2021 = next(m for m in result if m.fiscal_year == 2021)
        assert m2021.operating_cash_flow == 180_000_000

    def test_capex_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2022 = next(m for m in result if m.fiscal_year == 2022)
        assert m2022.capex == 60_000_000

    def test_rd_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2023 = next(m for m in result if m.fiscal_year == 2023)
        assert m2023.research_development == 112_000_000

    def test_gross_profit_extracted(self, sample_facts):
        result = extract_metrics(sample_facts)
        m2021 = next(m for m in result if m.fiscal_year == 2021)
        assert m2021.gross_profit == 400_000_000

    def test_year_filter(self, sample_facts):
        result = extract_metrics(sample_facts, years=[2022, 2023])
        assert len(result) == 2
        years = [m.fiscal_year for m in result]
        assert 2021 not in years

    def test_empty_facts_returns_empty(self):
        result = extract_metrics({"facts": {"us-gaap": {}}})
        assert result == []

    def test_excludes_quarterly_filings(self):
        facts = {
            "facts": {
                "us-gaap": {
                    "Revenues": {
                        "units": {
                            "USD": [
                                {"start": "2023-01-01", "end": "2023-03-31", "val": 300_000_000, "form": "10-Q"},
                                {"start": "2023-01-01", "end": "2023-12-31", "val": 1_000_000_000, "form": "10-K"},
                            ]
                        }
                    },
                    "NetIncomeLoss": {
                        "units": {
                            "USD": [
                                {"start": "2023-01-01", "end": "2023-12-31", "val": 100_000_000, "form": "10-K"},
                            ]
                        }
                    },
                }
            }
        }
        result = extract_metrics(facts)
        assert len(result) == 1
        assert result[0].revenue == 1_000_000_000
