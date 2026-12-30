import numpy as np
import pandas as pd
import pytest

from oemof.demand import bdew


def heat_profile(temperature, shlp_type="EFH", building_class=1, wind_class=1):
    return bdew.HeatBuilding(
        temperature.index,
        holidays=[],
        temperature=temperature,
        shlp_type=shlp_type,
        building_class=building_class,
        wind_class=wind_class,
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


@pytest.mark.parametrize("shlp_type", ["EFH", "MFH"])
@pytest.mark.parametrize(
    "invalid_class", [0, -1, 12, 1.5, "1", True, False, None]
)
def test_invalid_residential_building_class_raises(shlp_type, invalid_class):
    index = pd.date_range("2023-01-01", periods=24, freq="h")
    with pytest.raises(ValueError, match="Building class"):
        bdew.HeatBuilding(
            index,
            holidays=[],
            temperature=pd.Series(10.0, index=index),
            shlp_type=shlp_type,
            building_class=invalid_class,
            wind_class=1,
            annual_heat_demand=1000,
        )


@pytest.mark.parametrize("shlp_type", ["EFH", "MFH"])
def test_missing_residential_building_class_raises(shlp_type):
    index = pd.date_range("2023-01-01", periods=24, freq="h")
    with pytest.raises(ValueError, match="between 1 and 11"):
        bdew.HeatBuilding(
            index,
            holidays=[],
            temperature=pd.Series(10.0, index=index),
            shlp_type=shlp_type,
            wind_class=1,
            annual_heat_demand=1000,
        )


@pytest.mark.parametrize("invalid_class", [1, 11, -1, 1.0, True, False, None])
def test_invalid_non_residential_building_class_raises(invalid_class):
    index = pd.date_range("2023-01-01", periods=24, freq="h")
    with pytest.raises(ValueError, match="Building class"):
        bdew.HeatBuilding(
            index,
            holidays=[],
            temperature=pd.Series(10.0, index=index),
            shlp_type="GHD",
            building_class=invalid_class,
            wind_class=1,
            annual_heat_demand=1000,
        )


def test_non_residential_default_building_class():
    index = pd.date_range("2023-01-01", periods=5 * 24, freq="h")
    temperature = pd.Series(10.0, index=index)
    building = bdew.HeatBuilding(
        index,
        holidays=[],
        temperature=temperature,
        shlp_type="GHD",
        wind_class=1,
        annual_heat_demand=1000,
    )
    assert building.building_class == 0
    profile = building.get_bdew_profile()
    assert profile.notna().all()


@pytest.mark.parametrize("shlp_type", ["EFH", "MFH"])
@pytest.mark.parametrize("wind_class", [0, 1])
def test_residential_building_class_properties(shlp_type, wind_class):
    index = pd.date_range("2023-01-01", periods=20 * 24, freq="h")
    temperature = pd.Series(-5.0, index=index)
    temperature["2023-01-11":"2023-01-20"] = 20.0

    summer_to_winter = []
    params = {}
    for building_class in range(1, 12):
        building = bdew.HeatBuilding(
            index,
            holidays=[],
            temperature=temperature,
            shlp_type=shlp_type,
            building_class=np.int64(building_class),
            wind_class=wind_class,
            annual_heat_demand=1000,
        )
        assert building.building_class == building_class
        params[building_class] = building.get_sigmoid_parameters()
        profile = building.get_bdew_profile()
        assert profile.notna().all()
        if building_class <= 10:
            summer = profile["2023-01-15":"2023-01-20"].sum()
            winter = profile["2023-01-05":"2023-01-10"].sum()
            summer_to_winter.append(summer / winter)

    # Classes 1-10 have monotonically increasing summer/winter demand share.
    assert all(
        earlier < later
        for earlier, later in zip(summer_to_winter, summer_to_winter[1:])
    )
    # Class 11 sigmoid parameters match the arithmetic mean of classes 3 and 4.
    expected_11 = np.mean([params[3], params[4]], axis=0)
    assert np.allclose(params[11], expected_11, atol=1e-6, rtol=0)
