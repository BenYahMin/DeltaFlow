"""
Project DeltaFlow - Main Orchestration Pipeline
Coordinates real-time data ingestion, predictive modeling, signal execution, 
database logging, and outbound downstream communication updates.
"""

import logging
import sys
from data_ingestion import BinanceDataIngestion
from predictive_model import PredictiveModel
from signal_generator import DeltaFlowSignalGenerator
from database_manager import DeltaFlowDBManager
from notifier import DeltaFlowTelegramNotifier

# Enforce clean system-wide logging layouts
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("DeltaFlow.Orchestrator")

# PRODUCTION TELEMETRY CONFIGURATION
TELEGRAM_TOKEN = "telegram key"
TELEGRAM_CHAT_ID = "my chat id"


def run_deltaflow_pipeline():
    """Executes the end-to-end quantitative trading inference matrix sequence sequentially."""
    print("\n" + "=" * 60)
    print("🚀 EXECUTING DELTAFLOW REAL-TIME INFERENCE PIPELINE")
    print("=" * 60)

    try:
        # 1. Fetch Fresh Market Data Arrays
        logger.info("Initializing market data ingestion phase...")
        ingestion = BinanceDataIngestion(sandbox=True)
        symbol = 'BTC/USDT'
        df = ingestion.fetch_ohlcv(symbol, timeframe='1h', limit=500)
        
        if df is None or df.empty:
            logger.error("Ingested DataFrame array is empty. Aborting pipeline task sequence.")
            return
            
        latest_close = float(df['close'].iloc[-1])
        logger.info(f"Market Data Loaded | Current spot price for {symbol}: ${latest_close:,.2f}")

        # 2. Run Mathematical Forecast Engine (ARMA + GARCH)
        logger.info("Transferring data arrays to mathematical forecasting engines...")
        model = PredictiveModel(df)
        pipeline_outputs = model.fit_and_forecast()

        # 3. Process Statistical Forecast into Actionable Risk Matrices
        logger.info("Processing distribution outputs into risk-adjusted entry signals...")
        sig_engine = DeltaFlowSignalGenerator(entry_threshold=1.25)
        execution_order = sig_engine.generate_signal(
            pipeline_outputs['forecast'], 
            current_price=latest_close
        )

        # 4. Persist Execution Targets into Local Database Logs
        logger.info("Archiving tracking metrics to local persistent storage pool...")
        db_manager = DeltaFlowDBManager(db_name="deltaflow_metrics.db")
        db_manager.log_execution_signal(execution_order)

        # 5. Dispatch Instant Outbound Telemetric Alerts
        logger.info("Routing state changes downstream to Telegram notification socket...")
        notifier = DeltaFlowTelegramNotifier(token=TELEGRAM_TOKEN, chat_id=TELEGRAM_CHAT_ID)
        notifier.send_trade_alert(execution_order)

        # 6. Display Formatted Strategy Payload Summary
        print("\n" + "=" * 50)
        print("📋 PIPELINE RUN RESULTS SUMMARY")
        print("=" * 50)
        print(f"Target Timestamp:     {execution_order.get('timestamp')}")
        print(f"Signal Z-Score:       {execution_order.get('signal_z_score', 0.0):.4f}")
        print(f"Position Directive:   👉 {execution_order.get('position_directive')} 👈")
        
        if execution_order.get('position_directive') != "HOLD":
            tp = execution_order.get('take_profit_price', 0.0)
            sl = execution_order.get('stop_loss_price', 0.0)
            rr = execution_order.get('risk_reward_ratio', 0.0)
            print(f"Target Take-Profit:   ${tp:,.2f}")
            print(f"Target Stop-Loss:     ${sl:,.2f}")
            print(f"Risk-Reward Target:   {rr:.2f}x")
        else:
            print("Target Take-Profit:   N/A (Asset Status: Neutral/Hold)")
            print("Target Stop-Loss:     N/A (Asset Status: Neutral/Hold)")
            print("Risk-Reward Target:   N/A (Asset Status: Neutral/Hold)")
            
        print(f"Market Vol Regime:    {execution_order.get('market_regime')}")
        print("=" * 50 + "\n")

    except Exception as pipeline_error:
        logger.critical(f"System execution stalled due to unhandled pipeline structural failure: {pipeline_error}")
        sys.exit(1)


if __name__ == "__main__":
    run_deltaflow_pipeline()