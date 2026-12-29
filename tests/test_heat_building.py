import pandas as pd
import pytest

from oemof.demand import bdew


def heat_profile(temperature):
    return bdew.HeatBuilding(
        temperature.index,
        holidays=[],
        temperature=temperature,
        shlp_type="EFH",
        building_class=1,
        wind_class=1,
        annual_heat_demand=1000,
    ).get_bdew_profile()


@pytest.mark.parametrize("cold_day", [-20, -21, -35])
def test_cold_days(cold_day):
    index = pd.date_range("2023-01-01", periods=30 * 24, freq="h")
    temperature = pd.Series(10.0, index=index)
    temperature["2023-01-10":"2023-01-20"] = cold_day

    profile = heat_profile(temperature)

    assert profile.notna().all()
    assert profile["2023-01-20"].sum() > 2 * profile["2023-01-05"].sum()


def test_temperature_intervals():
    index = pd.date_range("2023-01-01", periods=5 * 24, freq="h")
    temperature = pd.Series(10.0, index=index)
    building = bdew.HeatBuilding(
        index,
        holidays=[],
        temperature=temperature,
        shlp_type="EFH",
        building_class=1,
        wind_class=1,
        annual_heat_demand=1000,
    )
    building.df["temperature_geo"] = [
        temp for temp in (-40.0, -20.0, -15.0, -14.9, 40.0) for _ in range(24)
    ]

    intervals = building.get_temperature_interval()

    assert intervals[::24].tolist() == [1, 1, 1, 2, 10]
