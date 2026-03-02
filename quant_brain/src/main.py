import zmq
import struct
import os
import time
import warnings

from predictor import TensorArbPredictor
from data_ingestion import MarketIngestionFeed

warnings.filterwarnings("ignore")


def run_ml_engine():
    print("=" * 50)
    print("[PYTHON ML BRAIN] Booting Quantitative Predictor...")
    print("=" * 50)

    # --- ENV CONFIG ---
    env_symbols = os.getenv("TARGET_SYMBOLS", "RELIANCE.NS,TCS.NS,INFY.NS")
    target_symbols = [s.strip() for s in env_symbols.split(",")]

    symbol_to_id = {sym: 1000 + i for i, sym in enumerate(target_symbols)}

    print(f"[CONFIG] Monitoring Assets: {target_symbols}")

    # --- ZMQ SETUP ---
    context = zmq.Context()
    push_address = os.getenv("ZMQ_PUSH_SOCKET", "ipc:///shared_sockets/trade_signals.ipc")

    signal_push = context.socket(zmq.PUSH)

    try:
        signal_push.connect(push_address)
        print(f"[IPC] Connected to Rust Engine at {push_address}")
    except Exception as e:
        print(f"[IPC ERROR] {e}")
        return

    # --- DATA FEED ---
    feed = MarketIngestionFeed(target_symbols)

    # --- MODEL INIT ---
    predictor = TensorArbPredictor()

    print(f"\n[ML BRAIN] Fetching historical data...")
    historical_df = feed.fetch_historical_training_data(days=5)

    if historical_df.empty:
        print("[ML FATAL] No training data available.")
        return

    predictor.train_model(historical_df)

    print("\n[ML BRAIN] Entering Live Inference Loop...")

    cooldowns = {sym: 0 for sym in target_symbols}

    while True:
        try:
            for symbol in target_symbols:

                if cooldowns[symbol] > 0:
                    cooldowns[symbol] -= 1
                    continue

                live_price = feed.poll_live_market(symbol)

                if live_price <= 0.0:
                    continue

                # Mock feature engineering
                features = {
                    'sma_10': live_price * 1.001,
                    'volatility_20': live_price * 0.005,
                    'momentum_5': live_price * -0.01
                }

                action = predictor.predict_action(features)

                if action == 1:
                    symbol_id = symbol_to_id[symbol]

                    payload = struct.pack('<I I d', symbol_id, action, float(live_price))
                    signal_push.send(payload)

                    print(f"[SIGNAL] {symbol} | BUY @ {live_price:.2f}")

                    cooldowns[symbol] = 30

            time.sleep(1)

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"[ML ERROR] {e}")
            time.sleep(2)


if __name__ == "__main__":
    run_ml_engine()