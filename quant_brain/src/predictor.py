import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
import warnings

# Suppress warnings for cleaner terminal output
warnings.filterwarnings("ignore")

class TensorArbPredictor:
    def __init__(self):
        # XGBoost configuration optimized for high-frequency tick data
        self.model = xgb.XGBClassifier(
            n_estimators=200,
            learning_rate=0.05,
            max_depth=5,
            objective='binary:logistic',
            eval_metric='logloss',
            n_jobs=-1 # Use all available CPU cores
        )
        self.is_trained = False

    def extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transforms raw ticks into quantitative features (Momentum, Volatility, Moving Averages).
        """
        df = df.copy()
        
        # We need the 'Close' price column from yfinance
        if 'Close' not in df.columns:
            return df
            
        df['sma_10'] = df['Close'].rolling(10).mean()
        df['volatility_20'] = df['Close'].rolling(20).std()
        df['momentum_5'] = df['Close'] - df['Close'].shift(5)
        
        # Target creation: 1 if price drops > 0.1% in the next 3 ticks (we want to BUY the dip)
        df['future_price'] = df['Close'].shift(-3)
        df['target'] = (df['future_price'] < (df['Close'] * 0.999)).astype(int)
        
        return df.dropna()

    def train_model(self, historical_data: pd.DataFrame):
        """
        Trains the model on the data ingested from data_ingestion.py
        """
        print("[ML BRAIN] Extracting features and compiling matrix...")
        processed_data = self.extract_features(historical_data)
        
        if processed_data.empty:
            print("[ML ERROR] Not enough historical data to train model.")
            return

        X = processed_data[['sma_10', 'volatility_20', 'momentum_5']]
        y = processed_data['target']
        
        # Chronological split to prevent data leakage in time-series
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, shuffle=False)
        
        print("[ML BRAIN] Fitting XGBoost Model...")
        self.model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
        self.is_trained = True
        print("[ML BRAIN] Training Complete. Ready for Inference.")

    def predict_crash_probability(self, live_features: np.ndarray) -> float:
        """ 
        Executes live inference.
        live_features should be a 1D array: [sma_10, volatility_20, momentum_5]
        """
        if not self.is_trained:
            return 0.0
            
        # Reshape for XGBoost prediction
        features = live_features.reshape(1, -1)
        # Returns probability of class 1 (Price crash/dip)
        return self.model.predict_proba(features)[0][1]