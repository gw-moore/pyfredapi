from types import SimpleNamespace
from unittest.mock import Mock, call

import pandas as pd
import pytest

from pyfredapi import series_collection


@pytest.mark.parametrize("api_key", ["explicit-test-key", None])
def test_collection_uses_one_api_key_for_all_series_requests(monkeypatch, api_key):
    get_key = Mock(return_value="configured-test-key")
    get_info = Mock(
        side_effect=lambda series_id, api_key=None: SimpleNamespace(id=series_id)
    )
    get_series = Mock(side_effect=lambda **kwargs: pd.DataFrame({"value": [1.0]}))
    monkeypatch.setattr(series_collection, "_get_api_key", get_key)
    monkeypatch.setattr(series_collection, "get_series_info", get_info)
    monkeypatch.setattr(series_collection, "get_series", get_series)

    collection = series_collection.SeriesCollection(
        "TEST_A", api_key=api_key, drop_realtime=False, sleep=0
    )
    collection.add("TEST_B")

    expected_key = api_key if api_key is not None else "configured-test-key"
    expected_calls = [
        call(series_id="TEST_A", api_key=expected_key),
        call(series_id="TEST_B", api_key=expected_key),
    ]
    assert get_info.call_args_list == expected_calls
    assert get_series.call_args_list == expected_calls
    assert get_key.call_count == (1 if api_key is None else 0)
