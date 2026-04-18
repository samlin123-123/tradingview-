from flask import Flask, request, jsonify
import okx.Trade as Trade
import okx.MarketData as MarketData
import os

app = Flask(__name__)

# === 設定你的 OKX API ===
API_KEY    = os.environ.get("OKX_API_KEY", "你的API_KEY")
SECRET_KEY = os.environ.get("OKX_SECRET_KEY", "你的SECRET_KEY")
PASSPHRASE = os.environ.get("OKX_PASSPHRASE", "你的PASSPHRASE")
FLAG       = "0"  # "0" = 真實交易, "1" = 模擬盤

SYMBOL     = "BTC-USDT"
ORDER_USDT = 100  # 每次下單金額

# 初始化 OKX client
tradeAPI  = Trade.TradeAPI(API_KEY, SECRET_KEY, PASSPHRASE, False, FLAG)
marketAPI = MarketData.MarketAPI(flag=FLAG)

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    print("收到訊號:", data)

    action = data.get("action", "").lower()  # "buy" 或 "sell"

    if action not in ["buy", "sell"]:
        return jsonify({"error": "action 必須是 buy 或 sell"}), 400

    # 取得目前市價，計算下單數量
    ticker = marketAPI.get_ticker(instId=SYMBOL)
    price  = float(ticker["data"][0]["last"])
    qty    = round(ORDER_USDT / price, 6)

    side = "buy" if action == "buy" else "sell"

    result = tradeAPI.place_order(
        instId  = SYMBOL,
        tdMode  = "cash",       # 現貨
        side    = side,
        ordType = "market",     # 市價單
        sz      = str(qty),
    )

    print("下單結果:", result)
    return jsonify(result)

@app.route("/", methods=["GET"])
def health():
    return "OKX Webhook Server running ✅"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
