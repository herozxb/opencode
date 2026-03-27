import time
import signal
import sys
import json
from pathlib import Path
from config_loader import load_config, setup_logging
from exchange import BinanceClient
from strategy import GridStrategy


class GridTradingBot:
    def __init__(self, config: dict, logger):
        self.logger = logger
        self.running = False

        binance_cfg = config["binance"]
        trading_cfg = config["trading"]

        self.client = BinanceClient(
            api_key=binance_cfg["api_key"],
            api_secret=binance_cfg["api_secret"],
            testnet=binance_cfg.get("testnet", True),
            logger=logger,
        )

        self.strategy = GridStrategy(
            symbol=trading_cfg["symbol"],
            grid_count=trading_cfg["grid_count"],
            price_range=trading_cfg["price_range"],
            quantity=trading_cfg["quantity"],
            trailing_stop=trading_cfg.get("trailing_stop", 0.0),
            max_trades=trading_cfg.get("max_trades", 0),
        )

        self.symbol = trading_cfg["symbol"]
        self.stats_file = Path("bot_stats.json")
        self.last_stats_save = 0

    def start(self):
        self.running = True
        self.logger.info(f"Grid Trading Bot started (Testnet: {self.client.testnet})")
        self.logger.warning(
            "⚠️ DISCLAIMER: This bot is for educational purposes only. Use at your own risk."
        )

        current_price = self.client.get_current_price(self.symbol)
        self.logger.info(f"Current {self.symbol} price: {current_price}")

        self.strategy.calculate_grid(current_price)
        self.logger.info(f"Grid levels calculated: {len(self.strategy.grid_levels)}")

        for level in self.strategy.grid_levels:
            self.logger.info(f"  Level {level.level}: {level.side} @ {level.price}")

        self.place_grid_orders()

        stats = self.strategy.get_stats()
        self.logger.info(f"Initial stats: {stats}")
        self.save_stats()

        try:
            while self.running:
                try:
                    self.check_and_fill()
                    self.log_stats_periodically()
                except Exception as e:
                    self.logger.error(f"Error in check loop: {e}")
                time.sleep(5)
        except KeyboardInterrupt:
            self.stop()

    def place_grid_orders(self):
        for level in self.strategy.grid_levels:
            if self.strategy.should_place_order(level.level, level.price):
                try:
                    order = self.client.place_limit_order(
                        symbol=self.symbol,
                        side=level.side,
                        quantity=self.strategy.quantity,
                        price=level.price,
                    )
                    self.strategy.orders[level.level] = order["orderId"]
                    self.logger.info(
                        f"Placed order ID: {order['orderId']} at level {level.level}"
                    )
                except Exception as e:
                    self.logger.error(
                        f"Failed to place order at level {level.level}: {e}"
                    )

    def check_and_fill(self):
        try:
            open_orders = self.client.get_open_orders(self.symbol)

            current_price = self.client.get_current_price(self.symbol)

            for order in open_orders:
                order_id = int(order["orderId"])
                order_price = float(order["price"])
                order_side = order["side"]
                order_status = order["status"]

                if order_status == "FILLED":
                    level = None
                    for lvl, oid in self.strategy.orders.items():
                        if oid == order_id:
                            level = lvl
                            break

                    if level is not None:
                        self.strategy.mark_filled(level, order_price)
                        self.logger.info(
                            f"✅ Order FILLED: {order_side} {self.strategy.quantity} {self.symbol} @ {order_price}"
                        )
                        del self.strategy.orders[level]

            if not open_orders:
                self.logger.info("No open orders, refreshing grid...")
                self.strategy.reset_filled()
                self.strategy.calculate_grid(current_price)
                self.place_grid_orders()
                self.logger.info(f"Grid refreshed at price {current_price}")

        except Exception as e:
            self.logger.error(f"Error in check_and_fill: {e}")

    def log_stats_periodically(self):
        current_time = time.time()
        if current_time - self.last_stats_save >= 60:
            stats = self.strategy.get_stats()
            self.logger.info(f"Stats: {stats}")
            self.save_stats()
            self.last_stats_save = current_time

    def save_stats(self):
        try:
            stats = self.strategy.get_stats()
            stats["orders"] = self.strategy.orders
            stats["timestamp"] = time.time()
            with open(self.stats_file, "w") as f:
                json.dump(stats, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to save stats: {e}")

    def stop(self):
        self.logger.info("Stopping bot...")
        self.running = False

        try:
            open_orders = self.client.get_open_orders(self.symbol)
            for order in open_orders:
                try:
                    self.client.cancel_order(self.symbol, int(order["orderId"]))
                    self.logger.info(f"Cancelled order {order['orderId']}")
                except Exception as e:
                    self.logger.error(f"Failed to cancel order {order['orderId']}: {e}")
        except Exception as e:
            self.logger.error(f"Error getting open orders: {e}")

        self.save_stats()
        stats = self.strategy.get_stats()
        self.logger.info(f"Final stats: {stats}")
        self.logger.info("Bot stopped")


def main():
    config = load_config()
    logger = setup_logging(config)

    logger.warning("=" * 50)
    logger.warning("CRYPTO GRID TRADING BOT - EDUCATIONAL USE ONLY")
    logger.warning("⚠️ NOT FINANCIAL ADVICE - TRADE AT YOUR OWN RISK")
    logger.warning("=" * 50)

    bot = GridTradingBot(config, logger)

    signal.signal(signal.SIGINT, lambda s, f: bot.stop())
    signal.signal(signal.SIGTERM, lambda s, f: bot.stop())

    bot.start()


if __name__ == "__main__":
    main()
