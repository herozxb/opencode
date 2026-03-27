from binance.spot import Spot as Client
from binance.lib.utils import get_timestamp
from binance.error import ClientError
import logging
import time


class BinanceClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        testnet: bool = True,
        logger: logging.Logger = None,
    ):
        self.logger = logger or logging.getLogger("grid_bot")
        self.testnet = testnet
        self.api_key = api_key
        self.api_secret = api_secret

        if testnet:
            base_url = "https://testnet.binance.vision"
        else:
            base_url = "https://api.binance.com"

        if api_key and api_secret:
            self.client = Client(api_key, api_secret, base_url=base_url)
            self.logger.info(f"Binance client initialized (Testnet: {testnet})")
        else:
            self.client = Client(base_url=base_url)
            self.logger.warning("No API keys provided - using public endpoints only")

    def get_current_price(self, symbol: str) -> float:
        for attempt in range(3):
            try:
                price = self.client.ticker_price(symbol)
                return float(price["price"])
            except Exception as e:
                self.logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < 2:
                    time.sleep(2)
                else:
                    self.logger.error(f"Error getting price: {e}")
                    raise

    def get_balance(self, asset: str) -> float:
        if not self.api_key or not self.api_secret:
            self.logger.warning("No API keys - cannot get balance")
            return 0.0

        try:
            account = self.client.account()
            for balance in account["balances"]:
                if balance["asset"] == asset:
                    return float(balance["free"])
            return 0.0
        except ClientError as e:
            self.logger.error(f"Error getting balance: {e}")
            raise

    def place_limit_order(
        self, symbol: str, side: str, quantity: float, price: float
    ) -> dict:
        if not self.api_key or not self.api_secret:
            raise ValueError("API keys required to place orders")

        try:
            order = self.client.new_order(
                symbol=symbol,
                side=side,
                type="LIMIT",
                timeInForce="GTC",
                quantity=quantity,
                price=price,
            )
            self.logger.info(f"Placed {side} order: {quantity} {symbol} @ {price}")
            return order
        except ClientError as e:
            self.logger.error(f"Error placing order: {e}")
            raise

    def cancel_order(self, symbol: str, order_id: int) -> dict:
        if not self.api_key or not self.api_secret:
            raise ValueError("API keys required to cancel orders")

        try:
            return self.client.cancel_order(symbol=symbol, orderId=order_id)
        except ClientError as e:
            self.logger.error(f"Error canceling order: {e}")
            raise

    def get_open_orders(self, symbol: str = None) -> list:
        if not self.api_key or not self.api_secret:
            self.logger.warning("No API keys - cannot get open orders")
            return []

        try:
            if symbol:
                return self.client.get_orders(symbol=symbol)
            return self.client.get_orders()
        except ClientError as e:
            self.logger.error(f"Error getting open orders: {e}")
            return []

    def get_order_status(self, symbol: str, order_id: int) -> dict:
        if not self.api_key or not self.api_secret:
            raise ValueError("API keys required to get order status")

        try:
            return self.client.get_order(symbol=symbol, orderId=order_id)
        except ClientError as e:
            self.logger.error(f"Error getting order status: {e}")
            raise

    def get_exchange_info(self, symbol: str = None) -> dict:
        try:
            if symbol:
                return self.client.exchange_info(symbol=symbol)
            return self.client.exchange_info()
        except ClientError as e:
            self.logger.error(f"Error getting exchange info: {e}")
            raise
