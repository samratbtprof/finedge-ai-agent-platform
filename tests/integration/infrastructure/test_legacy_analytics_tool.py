
"""
Characterization tests for the existing FinEdge analytics implementation.

Purpose:
    Establish and protect the current behaviour of the legacy analytics
    implementation before refactoring it into Clean Architecture layers.

Testing scope:
    1. Monthly analytics aggregation.
    2. Device-level analytics and conversion calculations.
    3. Empty-result handling.
    4. Percentage calculation.
    5. Input validation.
    6. Analytics file and JSON error handling.

These tests intentionally exercise the existing implementation through
its public functions. They do not test the OpenAI LLM or require API calls.

Important:
    These are characterization tests. They document existing behaviour,
    including behaviour that may be improved in a later implementation.
"""

import json

import pytest

from app.tools import analytics_tools


# =====================================================================
# 1. MONTHLY ANALYTICS AGGREGATION
# =====================================================================

@pytest.mark.parametrize(
    "period, expected_sessions, expected_starts, expected_completions, "
    "expected_session_conversion, expected_start_conversion",
    [
        (
            "2026-09",
            12000,
            3600,
            1440,
            12.00,
            40.00,
        ),
        (
            "2026-10",
            13500,
            3150,
            1125,
            8.33,
            35.71,
        ),
    ],
    ids=["september-2026", "october-2026"],
)
def test_monthly_analytics_aggregates_correctly(
    period,
    expected_sessions,
    expected_starts,
    expected_completions,
    expected_session_conversion,
    expected_start_conversion,
):
    """
    Verify monthly totals and conversion rates for the supplied dataset.

    Business context:
        FinEdge investigates a decline in personal-loan conversion
        between September and October 2026.

    The expected figures are independently derived from analytics.json.
    This test protects the existing aggregation and calculation behaviour.
    """

    # Restrict the query to one month so that the returned summary
    # can be compared directly with that month's source records.
    result = analytics_tools.load_analytics_metrics(
        start_period=period,
        end_period=period,
    )

    assert result["status"] == "success"
    assert result["record_count"] == 2

    monthly = result["monthly_summary"][0]

    # Verify that the correct reporting period was returned.
    assert monthly["period"] == period

    # Verify aggregated funnel volumes across mobile and desktop.
    assert monthly["sessions"] == expected_sessions
    assert monthly["application_starts"] == expected_starts
    assert monthly["applications_completed"] == expected_completions

    # Session-to-completion measures conversion from website visit
    # through to a successfully completed loan application.
    assert (
        monthly["session_to_completion_conversion_percent"]
        == expected_session_conversion
    )

    # Start-to-completion measures the proportion of initiated
    # applications that were successfully completed.
    assert (
        monthly["start_to_completion_rate_percent"]
        == expected_start_conversion
    )


# =====================================================================
# 2. DEVICE-LEVEL ANALYTICS
# =====================================================================

@pytest.mark.parametrize(
    "period, expected_mobile_rate, expected_desktop_rate",
    [
        ("2026-09", 35.00, 50.00),
        ("2026-10", 25.00, 50.00),
    ],
    ids=["september-2026", "october-2026"],
)
def test_device_breakdown_calculates_correctly(
    period,
    expected_mobile_rate,
    expected_desktop_rate,
):
    """
    Verify conversion rates independently for mobile and desktop.

    Business context:
        The case study identifies mobile experience deterioration
        as an area requiring further investigation.

        This test protects the segment-level conversion calculations.
        It does not establish that device performance caused the
        observed conversion decline.
    """

    result = analytics_tools.load_analytics_metrics(
        start_period=period,
        end_period=period,
    )

    breakdown = result["monthly_summary"][0]["device_breakdown"]

    # Build a lookup by device to avoid relying on the order of records.
    devices = {
        record["device"]: record
        for record in breakdown
    }

    assert set(devices.keys()) == {"mobile", "desktop"}

    # Compare application starts with completed applications
    # separately for each device segment.
    assert (
        devices["mobile"]["start_to_completion_rate_percent"]
        == expected_mobile_rate
    )

    assert (
        devices["desktop"]["start_to_completion_rate_percent"]
        == expected_desktop_rate
    )


def test_device_filter_returns_only_requested_device():
    """
    Verify that selecting mobile excludes desktop records.

    The period range contains two months, each with one mobile record.
    Therefore, the expected filtered record count is two.
    """

    result = analytics_tools.load_analytics_metrics(
        start_period="2026-09",
        end_period="2026-10",
        device="mobile",
    )

    assert result["status"] == "success"
    assert result["record_count"] == 2

    # Confirm every monthly result contains only the requested segment.
    for monthly in result["monthly_summary"]:
        assert len(monthly["device_breakdown"]) == 1
        assert monthly["device_breakdown"][0]["device"] == "mobile"


def test_device_breakdown_preserves_page_performance_and_form_errors():
    """
    Verify that operational friction indicators are retained.

    These fields are important to the original FinEdge use case because
    the Journey Analyst and Content Strategist will later use them
    alongside conversion metrics when investigating digital friction.
    """

    result = analytics_tools.load_analytics_metrics(
        start_period="2026-09",
        end_period="2026-10",
        device="mobile",
    )

    monthly_results = {
        monthly["period"]: monthly["device_breakdown"][0]
        for monthly in result["monthly_summary"]
    }

    # September mobile baseline.
    assert monthly_results["2026-09"]["average_page_load_seconds"] == 2.1
    assert monthly_results["2026-09"]["form_error_rate_percent"] == 8.0

    # October mobile measurements.
    assert monthly_results["2026-10"]["average_page_load_seconds"] == 4.8
    assert monthly_results["2026-10"]["form_error_rate_percent"] == 19.0


# =====================================================================
# 3. EMPTY DATA BEHAVIOUR
# =====================================================================

def test_no_matching_records_returns_no_data():
    """
    Verify the response when a valid period contains no source records.

    An empty result is not an application failure. The function should
    return an explicit no_data status and an empty monthly summary.
    """

    result = analytics_tools.load_analytics_metrics(
        start_period="2026-11",
        end_period="2026-12",
    )

    assert result["status"] == "no_data"
    assert result["record_count"] == 0
    assert result["monthly_summary"] == []


# =====================================================================
# 4. PERCENTAGE CALCULATION
# =====================================================================

def test_calculate_percentage_rounds_to_two_decimal_places():
    """
    Verify the percentage helper's two-decimal rounding behaviour.

    One completed application out of three starts represents 33.33%
    when rounded to two decimal places.
    """

    result = analytics_tools.calculate_percentage(1, 3)

    assert result == 33.33


def test_calculate_percentage_handles_zero_denominator():
    """
    Verify that a zero denominator does not cause division by zero.

    The existing implementation returns 0.0 in this situation.
    This test records that behaviour for later review.
    """

    result = analytics_tools.calculate_percentage(100, 0)

    assert result == 0.0


# =====================================================================
# 5. INPUT VALIDATION
# =====================================================================

def test_invalid_start_period_raises_value_error():
    """
    Reject a reporting period with an invalid month.

    YYYY-13 is not a valid calendar reporting period.
    """

    with pytest.raises(ValueError, match="Invalid start period"):
        analytics_tools.load_analytics_metrics(
            start_period="2026-13",
            end_period="2026-10",
        )


def test_invalid_end_period_raises_value_error():
    """
    Reject an invalid ending reporting period.
    """

    with pytest.raises(ValueError, match="Invalid end period"):
        analytics_tools.load_analytics_metrics(
            start_period="2026-09",
            end_period="2026-13",
        )


def test_start_period_after_end_period_raises_value_error():
    """
    Reject a reporting range where the starting month is later
    than the ending month.
    """

    with pytest.raises(
        ValueError,
        match="Start period cannot be later",
    ):
        analytics_tools.load_analytics_metrics(
            start_period="2026-10",
            end_period="2026-09",
        )


def test_invalid_device_raises_value_error():
    """
    Reject device segments that are not supported by the current tool.

    The existing implementation accepts all, mobile and desktop.
    """

    with pytest.raises(ValueError, match="Device must be"):
        analytics_tools.load_analytics_metrics(
            start_period="2026-09",
            end_period="2026-10",
            device="tablet",
        )


# =====================================================================
# 6. ANALYTICS DATA SOURCE FAILURE HANDLING
# =====================================================================

def test_missing_analytics_file_raises_file_not_found_error(
    monkeypatch,
    tmp_path,
):
    """
    Verify explicit failure handling when the analytics file is missing.

    pytest's tmp_path fixture provides an isolated temporary directory.
    monkeypatch replaces the configured dataset path for this test only.

    The real analytics.json file must remain untouched.
    """

    missing_file = tmp_path / "missing.json"

    monkeypatch.setattr(
        analytics_tools,
        "ANALYTICS_FILE",
        missing_file,
    )

    with pytest.raises(
        FileNotFoundError,
        match="Analytics file not found",
    ):
        analytics_tools.load_analytics_metrics(
            start_period="2026-09",
            end_period="2026-10",
        )


def test_invalid_json_raises_value_error(monkeypatch, tmp_path):
    """
    Verify that malformed JSON produces a meaningful application error.

    A temporary invalid file is used to simulate dataset corruption
    without modifying the actual project dataset.
    """

    invalid_file = tmp_path / "invalid.json"

    invalid_file.write_text(
        "{invalid json",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        analytics_tools,
        "ANALYTICS_FILE",
        invalid_file,
    )

    with pytest.raises(
        ValueError,
        match="Analytics JSON contains invalid",
    ):
        analytics_tools.load_analytics_metrics(
            start_period="2026-09",
            end_period="2026-10",
        )


def test_metrics_must_be_a_list(monkeypatch, tmp_path):
    """
    Verify that the dataset contains a list under the metrics key.

    The current implementation explicitly rejects a non-list metrics
    structure. This test protects that existing validation behaviour.
    """

    invalid_file = tmp_path / "invalid_structure.json"

    invalid_dataset = {
        "dataset_name": "Test Dataset",
        "metrics": {},
    }

    invalid_file.write_text(
        json.dumps(invalid_dataset),
        encoding="utf-8",
    )

    monkeypatch.setattr(
        analytics_tools,
        "ANALYTICS_FILE",
        invalid_file,
    )

    with pytest.raises(ValueError, match="metrics list"):
        analytics_tools.load_analytics_metrics(
            start_period="2026-09",
            end_period="2026-10",
        )
