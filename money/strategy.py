import math
import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class GridLevel:
    level: int
    price: float
    side: str
    filled: bool = False
    filled_price: Optional[float] = None
    filled_time: Optional[float] = None


@dataclass
class Trade:
    level: int
    side: str
    price: float
    quantity: float
    profit: Optional[float] = None
    timestamp: float = field(default_factory=time.time)


class GridStrategy:
    def __init__(
        self,
        symbol: str,
        grid_count: int,
        price_range: float,
        quantity: float,
        trailing_stop: float = 0.0,
        max_trades: int = 0,
    ):
        self.symbol = symbol
        self.grid_count = grid_count
        self.price_range = price_range
        self.quantity = quantity
        self.trailing_stop = trailing_stop
        self.max_trades = max_trades

        self.grid_levels: List[GridLevel] = []
        self.orders: Dict[int, int] = {}
        self.trades: List[Trade] = []
        self.total_profit = 0.0
        self.peak_profit = 0.0

        self.base_price: Optional[float] = None
        self.last_price: Optional[float] = None

    def calculate_grid(self, current_price: float):
        self.base_price = current_price
        lower = current_price * (1 - self.price_range)
        upper = current_price * (1 + self.price_range)
        step = (upper - lower) / (self.grid_count - 1)

        self.grid_levels = []
        for i in range(self.grid_count):
            price = lower + (step * i)
            side = "BUY" if i < self.grid_count // 2 else "SELL"
            self.grid_levels.append(
                GridLevel(level=i, price=round(price, 2), side=side)
            )

        return self.grid_levels

    def recalculate_grid(self, current_price: float, direction: str = "neutral"):
        """Recalculate grid based on new price and market direction"""
        if direction == "up":
            new_range = self.price_range * 0.5
        elif direction == "down":
            new_range = self.price_range * 1.5
        else:
            new_range = self.price_range

        lower = current_price * (1 - new_range)
        upper = current_price * (1 + new_range)
        step = (upper - lower) / (self.grid_count - 1)

        for i in range(self.grid_count):
            if i < len(self.grid_levels):
                self.grid_levels[i].price = round(lower + (step * i), 2)

    def get_order_price(self, level: int, current_price: float) -> float:
        if not self.grid_levels:
            self.calculate_grid(current_price)
        return self.grid_levels[level].price

    def should_place_order(self, level: int, current_price: float) -> bool:
        if not self.grid_levels or level >= len(self.grid_levels):
            return False

        if self.max_trades > 0 and len(self.trades) >= self.max_trades:
            return False

        return not self.grid_levels[level].filled

    def mark_filled(self, level: int, fill_price: float):
        if level < len(self.grid_levels):
            self.grid_levels[level].filled = True
            self.grid_levels[level].filled_price = fill_price
            self.grid_levels[level].filled_time = time.time()

            trade = Trade(
                level=level,
                side=self.grid_levels[level].side,
                price=fill_price,
                quantity=self.quantity,
            )
            self.trades.append(trade)
            self._calculate_profit()

    def _calculate_profit(self):
        """Calculate realized profit from completed round trips"""
        buys = [t for t in self.trades if t.side == "BUY"]
        sells = [t for t in self.trades if t.side == "SELL"]

        min_len = min(len(buys), len(sells))
        total_profit = 0.0

        for i in range(min_len):
            profit = (sells[i].price - buys[i].price) * self.quantity
            total_profit += profit
            sells[i].profit = profit
            buys[i].profit = -profit

        self.total_profit = total_profit
        if self.total_profit > self.peak_profit:
            self.peak_profit = self.total_profit

    def check_trailing_stop(self, current_price: float) -> Optional[float]:
        """Check if trailing stop is triggered"""
        if self.trailing_stop <= 0 or self.peak_profit <= 0:
            return None

        drawdown = (
            (self.peak_profit - self.total_profit) / self.peak_profit
            if self.peak_profit > 0
            else 0
        )

        if drawdown >= self.trailing_stop:
            return self.peak_profit
        return None

    def get_stats(self) -> Dict:
        """Get trading statistics"""
        return {
            "total_trades": len(self.trades),
            "filled_levels": sum(1 for gl in self.grid_levels if gl.filled),
            "total_profit": self.total_profit,
            "peak_profit": self.peak_profit,
            "current_drawdown": self.peak_profit - self.total_profit
            if self.peak_profit > 0
            else 0,
            "buys": len([t for t in self.trades if t.side == "BUY"]),
            "sells": len([t for t in self.trades if t.side == "SELL"]),
        }

    def reset_filled(self):
        """Reset filled status for grid levels (for grid refresh)"""
        for gl in self.grid_levels:
            gl.filled = False
            gl.filled_price = None
            gl.filled_time = None
