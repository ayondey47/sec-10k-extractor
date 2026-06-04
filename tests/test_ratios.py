import pytest
from src.extractor import AnnualMetrics
from src.ratios import compute_ratios, compute_ratios_series, FinancialRatios


@pytest.fixture
def full_metrics():
    return AnnualMetrics(
        fiscal_year=2023,
        revenue=1_400_000_000,
        gross_profit=560_000_000,
        operating_income=280_000_000,
        net_income=210_000_000,
        total_assets=2_800_000_000,
        total_liabilities=1_600_000_000,
        stockholders_equity=1_200_000_000,
        operating_cash_flow=260_000_000,
        capex=70_000_000,
        research_development=112_000_000,
    )


class TestComputeRatios:
    def test_returns_financial_ratios(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert isinstance(result, FinancialRatios)

    def test_fiscal_year_preserved(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.fiscal_year == 2023

    def test_gross_margin(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.gross_margin == pytest.approx(560 / 1400, abs=0.001)

    def test_operating_margin(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.operating_margin == pytest.approx(280 / 1400, abs=0.001)

    def test_net_margin(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.net_margin == pytest.approx(210 / 1400, abs=0.001)

    def test_return_on_assets(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.return_on_assets == pytest.approx(210 / 2800, abs=0.001)

    def test_return_on_equity(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.return_on_equity == pytest.approx(210 / 1200, abs=0.001)

    def test_debt_to_equity(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.debt_to_equity == pytest.approx(1600 / 1200, abs=0.001)

    def test_debt_to_assets(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.debt_to_assets == pytest.approx(1600 / 2800, abs=0.001)

    def test_free_cash_flow(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.free_cash_flow == pytest.approx(260_000_000 - 70_000_000)

    def test_rd_intensity(self, full_metrics):
        result = compute_ratios(full_metrics)
        assert result.rd_intensity == pytest.approx(112 / 1400, abs=0.001)

    def test_none_when_missing_revenue(self):
        m = AnnualMetrics(fiscal_year=2023, net_income=100_000_000)
        result = compute_ratios(m)
        assert result.net_margin is None
        assert result.gross_margin is None

    def test_none_when_zero_denominator(self):
        m = AnnualMetrics(fiscal_year=2023, net_income=100_000_000, stockholders_equity=0)
        result = compute_ratios(m)
        assert result.return_on_equity is None

    def test_none_when_missing_equity(self):
        m = AnnualMetrics(fiscal_year=2023, net_income=100_000_000)
        result = compute_ratios(m)
        assert result.return_on_equity is None

    def test_fcf_without_capex(self):
        m = AnnualMetrics(fiscal_year=2023, operating_cash_flow=200_000_000)
        result = compute_ratios(m)
        assert result.free_cash_flow == 200_000_000

    def test_fcf_none_without_ocf(self):
        m = AnnualMetrics(fiscal_year=2023)
        result = compute_ratios(m)
        assert result.free_cash_flow is None


class TestComputeRatiosSeries:
    def test_returns_list(self, full_metrics):
        m2 = AnnualMetrics(fiscal_year=2022, revenue=1_200_000_000, net_income=180_000_000,
                           total_assets=2_400_000_000, total_liabilities=1_400_000_000,
                           stockholders_equity=1_000_000_000, operating_cash_flow=220_000_000)
        result = compute_ratios_series([full_metrics, m2])
        assert len(result) == 2
        assert all(isinstance(r, FinancialRatios) for r in result)

    def test_years_match(self, full_metrics):
        m2 = AnnualMetrics(fiscal_year=2022, revenue=1_200_000_000)
        result = compute_ratios_series([full_metrics, m2])
        assert result[0].fiscal_year == 2023
        assert result[1].fiscal_year == 2022
