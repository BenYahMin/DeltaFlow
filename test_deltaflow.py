"""
Project DeltaFlow - Automated Unit Testing Gatekeeper
Validates mathematical modeling, data structures, and storage integrity loops.
"""

import sys
import os

# Dynamic path injection: Force Python to include the file's folder in its search path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Your existing project imports can now follow safely:
from predictive_model import PredictiveModel
from signal_generator import DeltaFlowSignalGenerator
from database_manager import DeltaFlowDBManager

import warnings
warnings.simplefilter("ignore", category=ResourceWarning)

import unittest
import os
import gc
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from predictive_model import PredictiveModel
from signal_generator import DeltaFlowSignalGenerator
from database_manager import DeltaFlowDBManager


class TestDeltaFlowCorePipeline(unittest.TestCase):
    """Execution matrix validating individual DeltaFlow micro-modules."""

    def setUp(self):
        """Generates predictable mock historical data structures before each test."""
        # Create 500 periods of synthetic log returns with known variance
        np.random.seed(42)
        simulated_returns = np.random.normal(0.0001, 0.005, 500)
        
        # Reconstruct synthetic close price array starting from an arbitrary base
        prices = [50000.0]
        for r in simulated_returns:
            prices.append(prices[-1] * np.exp(r))
            
        timestamps = pd.date_range(end=datetime.now(timezone.utc), periods=501, freq='1h')
        self.mock_df = pd.DataFrame({'close': prices}, index=timestamps)
        self.test_db_name = "test_pipeline_temp.db"

    def tearDown(self):
        """Guaranteed to execute after every single test method to wipe lingering file locks."""
        # Force garbage collection to close out any anonymous engine handles instantly
        gc.collect()
        
        # Clean up the test database file if any test left it behind
        if os.path.exists(self.test_db_name):
            try:
                os.remove(self.test_db_name)
            except OSError:
                pass  # Ignore if handles are momentarily releasing

    def test_predictive_model_math(self):
        """Verifies that the ARMA-GARCH framework processes inputs and returns correct types."""
        model = PredictiveModel(self.mock_df)
        outputs = model.fit_and_forecast()
        
        self.assertIn('forecast', outputs)
        forecast = outputs['forecast']
        
        # Ensure predictions are valid floating-point numbers, not NaN or infinite strings
        self.assertTrue(np.isfinite(forecast['forecasted_return']))
        self.assertTrue(forecast['forecasted_volatility'] > 0)

    def test_signal_generation_logic(self):
        """Validates that Z-scores map to correct risk directives and protect stop distances."""
        engine = DeltaFlowSignalGenerator(entry_threshold=1.0)
        
        # Test forced Extreme BUY Signal simulation bounds
        high_forecast = {'forecasted_return': 0.05, 'forecasted_volatility': 0.01}
        buy_order = engine.generate_signal(high_forecast, current_price=50000.0)
        self.assertEqual(buy_order['position_directive'], "BUY")
        self.assertGreater(buy_order['take_profit_price'], 50000.0)
        
        # Test Neutral HOLD bounds
        neutral_forecast = {'forecasted_return': 0.0, 'forecasted_volatility': 0.01}
        hold_order = engine.generate_signal(neutral_forecast, current_price=50000.0)
        self.assertEqual(hold_order['position_directive'], "HOLD")

    def test_database_persistence_and_teardown(self):
        """Confirms SQLite writes work cleanly and free up active OS file lock streams."""
        db_manager = DeltaFlowDBManager(db_name=self.test_db_name)
        
        mock_payload = {
            'timestamp': str(datetime.now(timezone.utc)),
            'current_price': 60000.0,
            'signal_z_score': 0.0,
            'position_directive': "HOLD",
            'market_regime': "NORMAL_VOLATILITY"
        }
        
        # Assert database captures and commits data cleanly
        write_status = db_manager.log_execution_signal(mock_payload)
        self.assertTrue(write_status)
        
        extracted_df = db_manager.fetch_historical_logs(limit=1)
        self.assertEqual(len(extracted_df), 1)
        
        # Defensively close internal connection references directly via the instance attributes
        if hasattr(db_manager, 'conn') and db_manager.conn:
            db_manager.conn.close()
            
        db_path = db_manager.db_path
        del extracted_df
        del db_manager


if __name__ == '__main__':
    unittest.main()