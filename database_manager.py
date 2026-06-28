"""
Project DeltaFlow - Production Persistence Node
Manages thread-safe local SQLite transaction channels to store 
forecasting histories, quantitative signals, and system execution metrics.
"""

import logging
import os
import sqlite3
import gc
from datetime import datetime, timezone
from typing import Dict, Any
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("DeltaFlow.DatabaseManager")


class DeltaFlowDBManager:
    """Manages thread-safe local SQLite connection pipelines and analytical log auditing."""

    def __init__(self, db_name: str = "deltaflow_metrics.db"):
        """
        Initializes connection parameters and resolves absolute path references.
        
        Args:
            db_name: Target filename string for the SQLite file (default: 'deltaflow_metrics.db')
        """
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(base_dir, db_name)
        self._initialize_database()

    def _get_connection(self) -> sqlite3.Connection:
        """
        Generates an isolated, thread-safe database connection channel.
        Enforces timeout limits to cushion concurrent read/write locks gracefully.
        """
        return sqlite3.connect(self.db_path, check_same_thread=False, timeout=10.0)

    def _initialize_database(self):
        """Compiles the primary execution logs table schema if missing from the workspace."""
        query = """
        CREATE TABLE IF NOT EXISTS signal_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            current_price REAL NOT NULL,
            signal_z_score REAL NOT NULL,
            position_directive TEXT NOT NULL,
            take_profit_price REAL,
            stop_loss_price REAL,
            risk_reward_ratio REAL,
            market_regime TEXT NOT NULL,
            logged_at TEXT NOT NULL
        );
        """
        try:
            with self._get_connection() as conn:
                conn.execute(query)
                conn.commit()
            logger.info(f"Database schema validated and synchronized at: {self.db_path}")
        except Exception as e:
            logger.error(f"Failed to compile SQLite database tracking schema: {e}")
            raise

    def log_execution_signal(self, payload: Dict[str, Any]) -> bool:
        """
        Records a structured signal dictionary directly to the local audit table.

        Args:
            payload: Quant metrics payload generated from your SignalGenerator module.
            
        Returns:
            Boolean status flag indicating a successful transaction commit.
        """
        query = """
        INSERT INTO signal_logs (
            timestamp, current_price, signal_z_score, position_directive,
            take_profit_price, stop_loss_price, risk_reward_ratio, market_regime, logged_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
        """
        try:
            ts_str = str(payload.get('timestamp', datetime.now(timezone.utc)))
            now_str = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')

            params = (
                ts_str,
                float(payload.get('current_price', 0.0)),
                float(payload.get('signal_z_score', 0.0)),
                str(payload.get('position_directive', 'UNKNOWN')),
                payload.get('take_profit_price'),
                payload.get('stop_loss_price'),
                payload.get('risk_reward_ratio'),
                str(payload.get('market_regime', 'NORMAL_VOLATILITY')),
                now_str
            )

            with self._get_connection() as conn:
                conn.execute(query, params)
                conn.commit()
            
            logger.info("Recorded pipeline execution tracking metrics to local database partition.")
            return True
        except Exception as e:
            logger.error(f"Failed to execute database write transaction: {e}")
            return False

    def fetch_historical_logs(self, limit: int = 100) -> pd.DataFrame:
        """
        Pulls historical data logs directly into a structured DataFrame.
        """
        query = "SELECT * FROM signal_logs ORDER BY id DESC LIMIT ?;"
        conn = self._get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=(limit,))
            return df
        except Exception as e:
            logger.error(f"Failed to extract metric logs from database: {e}")
            return pd.DataFrame()
        finally:
            conn.close()


if __name__ == "__main__":
    print("=" * 60)
    print("🔬 RUNNING DATABASE SUB-SYSTEM STORAGE DIAGNOSTICS")
    print("=" * 60)
    
    test_db_filename = "test_diagnostic.db"
    manager = DeltaFlowDBManager(test_db_filename)
    
    mock_payload = {
        'timestamp': "2026-06-28 12:00:00",
        'current_price': 64250.50,
        'signal_z_score': 1.645,
        'position_directive': "BUY",
        'take_profit_price': 65500.00,
        'stop_loss_price': 63100.00,
        'risk_reward_ratio': 1.33,
        'market_regime': "NORMAL_VOLATILITY"
    }
    
    if manager.log_execution_signal(mock_payload):
        extracted_df = manager.fetch_historical_logs(limit=1)
        print(f"\nSuccessfully Extracted Check Frame (Shape: {extracted_df.shape}):")
        print(extracted_df)
        
        # FIXED: Explicitly unbind memory references to clear underlying file map streams
        del extracted_df
    
    # Force a garbage collection sweep to completely unhook lingering Windows locks
    del manager
    gc.collect()
    
    target_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), test_db_filename)
    if os.path.exists(target_file_path):
        try:
            os.remove(target_file_path)
            print("\n🗑️ Test diagnostic database storage cleanly deleted from workspace.")
        except Exception as error_msg:
            print(f"\n⚠️ Teardown deferred: {error_msg}")