import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
import warnings

warnings.filterwarnings("ignore")


class TensorArbPredictor:
    def __init__(self):
        self.model = xgb.XGBClassifier(
            n_estimators=200,
            learning_rate=0.05,
            max_depth=5,
            objective='binary:logistic',
            eval_metric='logloss',
            n_jobs=-1
        )
        self.is_trained = False

    def extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()

        # Handle MultiIndex from yfinance
        if isinstance(df.columns, pd.MultiIndex):
            # Take first asset only for now
            df = df.xs(df.columns.levels[1][0], axis=1, level=1)

        if 'Close' not in df.columns:
            print("[ML ERROR] Close column missing.")
            return pd.DataFrame()

        df['sma_10'] = df['Close'].rolling(10).mean()
        df['volatility_20'] = df['Close'].rolling(20).std()
        df['momentum_5'] = df['Close'] - df['Close'].shift(5)

        df['future_price'] = df['Close'].shift(-3)
        df['target'] = (df['future_price'] < (df['Close'] * 0.999)).astype(int)

        return df.dropna()

    def train_model(self, historical_data: pd.DataFrame):
        print("[ML BRAIN] Extracting features...")
        processed_data = self.extract_features(historical_data)

        required_cols = ['sma_10', 'volatility_20', 'momentum_5', 'target']

        if processed_data.empty or not all(col in processed_data.columns for col in required_cols):
            print("[ML ERROR] Feature extraction failed. Training skipped.")
            return

        X = processed_data[['sma_10', 'volatility_20', 'momentum_5']]
        y = processed_data['target']

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.1, shuffle=False
        )

        print("[ML BRAIN] Training XGBoost...")
        self.model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)

        self.is_trained = True
        print("[ML BRAIN] Training Complete.")

    def predict_action(self, feature_dict: dict) -> int:
        """
        Takes dict:
        {
            'sma_10': value,
            'volatility_20': value,
            'momentum_5': value
        }
        Returns:
            1 → BUY
            0 → NO ACTION
        """

        if not self.is_trained:
            return 0

        features = np.array([
            feature_dict['sma_10'],
            feature_dict['volatility_20'],
            feature_dict['momentum_5']
        ]).reshape(1, -1)

        probability = self.model.predict_proba(features)[0][1]

        # Threshold (tune later)
        return 1 if probability > 0.6 else 0