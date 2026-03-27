# Crypto Grid Trading Bot

A professional-grade grid trading bot for Binance with web dashboard monitoring.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.8+-yellow)

## ⚠️ IMPORTANT DISCLAIMERS - READ BEFORE USE

**THIS SOFTWARE IS FOR EDUCATIONAL AND DEMONSTRATION PURPOSES ONLY.**

1. **NO FINANCIAL ADVICE** - This bot is not financial advice. Trading cryptocurrency involves substantial risk of loss. You may lose your entire investment.

2. **USE AT YOUR OWN RISK** - The authors assume no liability for any losses incurred while using this software.

3. **TESTNET FIRST** - Always test on Binance Testnet first. Never deploy with real funds until you fully understand the risks.

4. **NOT A GUARANTEE** - Past performance does not guarantee future results. Grid trading can result in significant losses, especially in strongly trending markets.

5. **LOCAL USE ONLY** - This runs locally on your machine. No cloud service, no托管 - you have full control and full responsibility for any gains or losses.

6. **NOT FOR PRODUCTION** - This is a template/educational project. Not production-ready. Use at your own risk.

## Legal Notice

By using this software, you agree that:
- You are responsible for your own trading decisions
- You will comply with all applicable laws in your jurisdiction
- You will not hold the developers liable for any losses
- You have read and understood these disclaimers
- This software is provided "as is" without any warranties

---

## Features

- 📊 **Grid Trading Strategy** - Buy low, sell high within configurable price range
- 🌐 **Web Dashboard** - Real-time monitoring dashboard (Flask)
- 📈 **Statistics Tracking** - Track trades, profit/loss, drawdown
- 🔄 **Auto Grid Refresh** - Automatically recalculates grid when all orders filled
- 🛡️ **Safety Features** - Trailing stop, max trades limit
- ⚙️ **Configurable** - Adjust grid count, price range, quantity via config

## Requirements

- Python 3.8+
- Binance account (testnet or production)
- Internet connection

## Installation

```bash
# Clone or download this project
cd money

# Install dependencies
pip install -r requirements.txt

# Copy example config
cp config.example.yaml config.yaml
```

## Configuration

Edit `config.yaml`:

```yaml
binance:
  api_key: "YOUR_BINANCE_API_KEY"
  api_secret: "YOUR_BINANCE_API_SECRET"
  testnet: true  # Start with true!

trading:
  symbol: "BTCUSDT"
  quantity: 0.001
  grid_count: 10
  price_range: 0.05
  # Optional:
  trailing_stop: 0.0   # Exit if profit drops by X (0.1 = 10%)
  max_trades: 0          # 0 = unlimited

logging:
  level: "INFO"
```

### Getting Binance API Keys

1. Log into [Binance](https://www.binance.com)
2. Go to API Management (Account → API Management)
3. Create new API key
4. Set permissions to "Read Only" or "Enable Trading"
5. **Enable IP restriction** for security
6. Test with testnet first

## Usage

### Start Trading Bot

```bash
python main.py
```

### Start Dashboard (separate terminal)

```bash
python dashboard.py
```

Then open http://localhost:5000

### Quick Test (No API Keys)

You can test without API keys to see the dashboard:
```bash
# Create a fake stats file
echo '{"total_trades": 10, "filled_levels": 5, "total_profit": 0.0015, "peak_profit": 0.002}' > bot_stats.json

# Start dashboard
python dashboard.py
```

## How Grid Trading Works

1. **Set Price Range** - Bot calculates grid levels within ±X% of current price
2. **Place Orders** - Limit orders placed at each grid level (BUY below, SELL above)
3. **Wait** - When price hits a level, order executes
4. **Profit** - Opposite side order at another level captures profit
5. **Refresh** - When all orders filled, grid recalculates

**Example**: Price $50,000, range 5%, 10 levels:
- Levels at $47,500 to $52,500
- Bot places 5 BUY orders, 5 SELL orders
- Price drops → BUY orders fill → price rises → SELL orders capture profit

## Risk Management

- Start with small amounts
- Use testnet first
- Monitor the bot regularly
- Set `max_trades` to limit exposure
- Use `trailing_stop` to protect profits

## Security Best Practices

- Enable IP restriction on Binance API keys
- Use trade-only permissions (disable withdrawal)
- Never share your API keys
- Don't commit credentials to git
- Regularly rotate API keys
- Keep your computer secure

## Files

```
money/
├── main.py           # Main trading bot
├── dashboard.py     # Web dashboard
├── strategy.py      # Grid strategy logic
├── exchange.py      # Binance API client
├── config_loader.py # Config management
├── config.yaml      # Your configuration
├── config.example.yaml # Example config
├── requirements.txt # Python dependencies
├── setup.py         # Package setup
├── LICENSE          # MIT License
├── bot_stats.json   # Trading statistics (generated)
└── README.md        # This file
```

## Disclaimer of Liability

THIS SOFTWARE IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND.

IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, ARISING FROM OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.

Cryptocurrency trading is highly speculative and risky. Only trade with money
you can afford to lose. This software is for educational purposes to learn
about algorithmic trading concepts.

---

**By using this software, you acknowledge that you have read, understood, and
agree to accept all risks associated with cryptocurrency trading.**