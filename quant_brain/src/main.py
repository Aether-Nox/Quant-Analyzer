import zmq
import struct
import os
import time
import numpy as np
import warnings

# Import our custom modules
from predictor import TensorArbPredictor
from data_ingestion import MarketIngestionFeed

# Suppress yfinance and XGBoost warnings for a clean terminal
warnings.filterwarnings("ignore")

def run_ml_engine():
    print("="*50)
    print("[PYTHON ML BRAIN] Booting Quantitative Predictor...")
    print("="*50)

    # 1. Initialize ZeroMQ IPC PUSH Socket (Talking to Rust)
    context = zmq.Context()
    push_address = os.getenv("ZMQ_PUSH_SOCKET", "ipc:///tmp/trade_signals.ipc")
    
    signal_push = context.socket(zmq.PUSH)
    # We use connect() here because Rust uses bind() in our architecture
    try:
        signal_push.connect(push_address)
        print(f"[IPC] Successfully connected ZMQ PUSH socket to {push_address}")
    except Exception as e:
        print(f"[IPC ERROR] Failed to connect to ZeroMQ socket: {e}")
        return

    # 2. Initialize Data Ingestion
    # We will use highly liquid NSE stocks as our test bed
    target_symbols = ["RELIANCE.NS", "TCS.NS", "ZOMATO.NS"]
    feed = MarketIngestionFeed(target_symbols)

    # 3. Initialize and Train the Model
    predictor = TensorArbPredictor()
    
    print("\n[ML BRAIN] Phase 1: Historical Data Ingestion & Training")
    historical_df = feed.fetch_historical_training_data(days=5) # 5 days of 1-min ticks
    
    if historical_df.empty:
        print("[ML FATAL] No historical data fetched. Exiting.")
        return
        
    predictor.train_model(historical_df)

    # 4. The Live Execution Loop
    print("\n[ML BRAIN] Phase 2: Entering Live Inference Loop...")
    
    # Internal state to prevent spamming the exact same trade every second
    cooldowns = {sym: 0 for sym in target_symbols}
    symbol_to_id = {"RELIANCE.NS": 1001, "TCS.NS": 1002, "ZOMATO.NS": 1003}

    while True:
        try:
            for symbol in target_symbols:
                # Decrement cooldown
                if cooldowns[symbol] > 0:
                    cooldowns[symbol] -= 1
                    continue

                # Fetch the absolute latest tick
                live_price = feed.poll_live_market(symbol)
                if live_price <= 0.0:
                    continue

                # In a true HFT system, we would maintain a rolling buffer of the last 20 ticks.
                # For this implementation, we will mock the live feature array based on the current price 
                # to trigger the inference engine. 
                # Features: [sma_10, volatility_20, momentum_5]
                mock_features = np.array([
                    live_price * 1.001, # Mock SMA
                    live_price * 0.005, # Mock Volatility
                    live_price * -0.01  # Mock Momentum (Negative = Dropping)
                ])

                # Run XGBoost Inference
                crash_prob = predictor.predict_crash_probability(mock_features)

                # If the AI is >85% confident the price will drop/bounce
                if crash_prob > 0.85:
                    symbol_id = symbol_to_id[symbol]
                    action = 1 # 1 = BUY
                    
                    # Pack into 16 bytes for Rust (C-struct: u32, u32, f64)
                    payload = struct.pack('<I I d', symbol_id, action, float(live_price))
                    signal_push.send(payload)
                    
                    print(f"[SIGNAL FIRED] {symbol} | Prob: {crash_prob:.2f} | Action: BUY @ ₹{live_price:.2f}")
                    
                    # Put this symbol on a 60-second cooldown so we don't drain our ₹500 instantly
                    cooldowns[symbol] = 60 

            # Sleep to respect Yahoo Finance API limits (Since we are polling, not using premium websockets yet)
            time.sleep(1)

        except KeyboardInterrupt:
            print("\n[ML BRAIN] Shutting down gracefully...")
            break
        except Exception as e:
            print(f"\n[ML ERROR] Exception in inference loop: {e}")
            time.sleep(5) # Backoff on error

if __name__ == "__main__":
    run_ml_engine()