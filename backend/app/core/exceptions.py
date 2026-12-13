class QRTLDataError(Exception):
    """Base exception for QRTL market-data errors."""


class ProviderError(QRTLDataError):
    """Raised when a market-data provider fails."""


class DataNormalizationError(QRTLDataError):
    """Raised when provider data cannot be normalized."""


class DataValidationError(QRTLDataError):
    """Raised when normalized market data fails validation."""