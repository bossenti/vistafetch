from datetime import date
from unittest.mock import patch

import pytest
from requests import HTTPError

from vistafetch import (
    ApiResponseError,
    MarketInfoUnavailableError,
    NoSearchResultsError,
    VistaFetchClient,
    VistaFetchError,
)
from vistafetch.model.asset import Stock
from vistafetch.model.asset.financial_asset_type import FinancialAssetType
from vistafetch.model.search_result import SearchResult


def test_exception_hierarchy_is_backward_compatible():
    for exc_cls in (
        ApiResponseError,
        MarketInfoUnavailableError,
        NoSearchResultsError,
    ):
        assert issubclass(exc_cls, VistaFetchError)
        assert issubclass(exc_cls, RuntimeError)


def test_empty_search_result_raises_no_search_results_error():
    result = SearchResult.model_construct(search_value="missing", assets=[])
    with pytest.raises(NoSearchResultsError, match="missing"):
        result.get()


def test_search_api_error_preserves_http_cause():
    error = HTTPError("search error")
    with patch("vistafetch.client.api_session") as session:
        session.get.return_value.raise_for_status.side_effect = error
        with pytest.raises(ApiResponseError, match="search error") as caught:
            VistaFetchClient.search_asset("something")
    assert caught.value.__cause__ is error
    assert isinstance(caught.value, RuntimeError)


def test_latest_price_http_error_preserves_http_cause():
    asset = Stock.model_construct(entity_type=FinancialAssetType.STOCK, isin="TEST")
    error = HTTPError("price error")
    with patch("vistafetch.model.asset.financial_asset.api_session") as session:
        session.get.return_value.raise_for_status.side_effect = error
        with pytest.raises(ApiResponseError, match="price error") as caught:
            asset.get_latest_price_data()
    assert caught.value.__cause__ is error
    assert isinstance(caught.value, RuntimeError)


def test_day_price_rejects_missing_market_before_request():
    asset = Stock.model_construct(
        entity_type=FinancialAssetType.STOCK, isin="TEST", market=None
    )
    with (
        patch.object(asset, "_FinancialAsset__query_latest_price_data"),
        patch("vistafetch.model.asset.financial_asset.api_session") as session,
    ):
        with pytest.raises(MarketInfoUnavailableError, match="No market information"):
            asset.get_day_price_data(date(2026, 1, 1))
        session.get.assert_not_called()
