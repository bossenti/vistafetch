"""Custom exceptions raised by vistafetch."""


class VistaFetchError(Exception):
    """Base class for VistaFetch-specific exceptions."""


class ApiResponseError(VistaFetchError, RuntimeError):
    """Raised when the Onvista API returns an HTTP error status."""


class MarketInfoUnavailableError(VistaFetchError, RuntimeError):
    """Raised when price data is requested without market metadata."""


class NoSearchResultsError(VistaFetchError, RuntimeError):
    """Raised when selecting an asset from an empty search result."""
