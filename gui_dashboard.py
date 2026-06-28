"""
Project DeltaFlow - Desktop Dashboard Control UI (Fast-Cycle Test Mode)
Provides a high-performance graphical interface for tracking real-time quantitative pipelines.
Configured to loop and run inference passes sequentially every 1 second, with duplicate alert filtering.
"""

import customtkinter as ctk
import threading
import time
from datetime import datetime, timedelta
import sys
import os

# Import existing core modules
from data_ingestion import BinanceDataIngestion
from predictive_model import PredictiveModel
from signal_generator import DeltaFlowSignalGenerator
from database_manager import DeltaFlowDBManager
from notifier import DeltaFlowTelegramNotifier

# Production tracking nodes configuration
TELEGRAM_TOKEN = "bot"
TELEGRAM_CHAT_ID = "Ill put my chat id later"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class DeltaFlowGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("Project DeltaFlow // Live Inference Control Dashboard")
        self.geometry("900x550")
        self.resizable(False, False)

        self.is_running = False
        self.last_directive = None  # Historical state node to isolate signal deltas
        self._build_ui_layout()

    def _build_ui_layout(self):
        """Compiles the graphical component placement grids."""
        
        # --- TITLE HEADER ---
        self.header_label = ctk.CTkLabel(
            self, text="⚡ PROJECT DELTAFLOW INFERENCE MATRIX ⚡", 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.header_label.pack(pady=15)

        # --- MAIN METRIC CONTAINER FRAME ---
        self.metrics_frame = ctk.CTkFrame(self)
        self.metrics_frame.pack(pady=10, padx=20, fill="x")

        # Column 1: Market Status
        self.lbl_price = ctk.CTkLabel(self.metrics_frame, text="BTC/USDT Close:\n$0.00", font=ctk.CTkFont(size=14))
        self.lbl_price.grid(row=0, column=0, padx=40, pady=15)

        # Column 2: Statistical Returns
        self.lbl_return = ctk.CTkLabel(self.metrics_frame, text="Forecast Return:\n0.000000", font=ctk.CTkFont(size=14))
        self.lbl_return.grid(row=0, column=1, padx=40, pady=15)

        # Column 3: GARCH Volatility
        self.lbl_vol = ctk.CTkLabel(self.metrics_frame, text="Forecast Volatility:\n0.000000", font=ctk.CTkFont(size=14))
        self.lbl_vol.grid(row=0, column=2, padx=40, pady=15)

        # Column 4: Execution Directive Action Box
        self.lbl_signal = ctk.CTkLabel(
            self.metrics_frame, text="POSITION DIRECTIVE:\nSTANDBY", 
            font=ctk.CTkFont(size=15, weight="bold"), text_color="#A9A9A9"
        )
        self.lbl_signal.grid(row=0, column=3, padx=40, pady=15)

        # --- MONITORING CONSOLE LOG DISPLAY ---
        self.console_frame = ctk.CTkFrame(self)
        self.console_frame.pack(pady=15, padx=20, fill="both", expand=True)

        self.console_title = ctk.CTkLabel(self.console_frame, text="System Core Output Logs:", font=ctk.CTkFont(size=12, weight="bold"))
        self.console_title.pack(anchor="w", padx=15, pady=5)

        self.txt_console = ctk.CTkTextbox(self.console_frame, font=ctk.CTkFont(family="Consolas", size=12))
        self.txt_console.pack(fill="both", expand=True, padx=15, pady=10)
        self.write_log("System initialized. Ready to launch production loop tracking.")

        # --- ENGINE OPERATION CONTROL BUTTONS ---
        self.btn_toggle = ctk.CTkButton(
            self, text="START AUTOMATED PIPELINE ENGINE", 
            fg_color="#1f538d", hover_color="#14375e", 
            command=self.toggle_engine_state, font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_toggle.pack(pady=20)

    def write_log(self, text: str):
        """Thread-safe append tool to handle pushing text strings into the terminal textbox."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.txt_console.insert("end", f"[{timestamp}] {text}\n")
        self.txt_console.see("end")

    def toggle_engine_state(self):
        """Starts or safely halts the background thread operations loop."""
        if not self.is_running:
            self.is_running = True
            self.btn_toggle.configure(text="STOP ENGINE DAEMON", fg_color="#942929", hover_color="#6e1e1e")
            self.write_log("Activating background thread orchestration parameters...")
            
            # Fire up background automated loop safely without hanging the window frame UI
            self.worker_thread = threading.Thread(target=self.scheduler_loop, daemon=True)
            self.worker_thread.start()
        else:
            self.is_running = False
            self.btn_toggle.configure(text="START AUTOMATED PIPELINE ENGINE", fg_color="#1f538d", hover_color="#14375e")
            self.write_log("Deactivating loop locks. Engine will spin down safely.")

    def scheduler_loop(self):
        """Background loop tracking time intervals configured for 1-second stress-testing."""
        while self.is_running:
            try:
                # Instantly execute the entire model sequence loop block
                self.run_inference_cycle()
                
                # Strict 1-second interval execution window
                seconds_to_wait = 1.0
                
                if not self.is_running:
                    break
                time.sleep(seconds_to_wait)
                    
            except Exception as e:
                self.write_log(f"Critical execution error: {e}")
                time.sleep(5)  # Cooldown safety buffer before attempting restart

    def run_inference_cycle(self):
        """Executes full mathematical forecasting and targets display matrix fields."""
        self.write_log("Fetching fresh data from Binance exchange network node...")
        
        ingestion = BinanceDataIngestion(sandbox=True)
        df = ingestion.fetch_ohlcv('BTC/USDT', timeframe='1h', limit=500)
        
        if df.empty:
            self.write_log("❌ Error: Ingested DataFrame empty. Execution dropped.")
            return
            
        latest_close = df['close'].iloc[-1]
        self.lbl_price.configure(text=f"BTC/USDT Close:\n${latest_close:,.2f}")

        self.write_log("Fitting ARMA-GARCH pipeline configurations...")
        model = PredictiveModel(df)
        pipeline_outputs = model.fit_and_forecast()
        
        fc_ret = pipeline_outputs['forecast']['forecasted_return']
        fc_vol = pipeline_outputs['forecast']['forecasted_volatility']
        
        self.lbl_return.configure(text=f"Forecast Return:\n{fc_ret:.6f}")
        self.lbl_vol.configure(text=f"Forecast Volatility:\n{fc_vol:.6f}")

        # Process Signals
        sig_engine = DeltaFlowSignalGenerator(entry_threshold=1.25)
        execution_order = sig_engine.generate_signal(pipeline_outputs['forecast'], current_price=latest_close)
        
        # Color code directive actions
        directive = execution_order['position_directive']
        if directive == "BUY":
            self.lbl_signal.configure(text=f"POSITION DIRECTIVE:\n{directive}", text_color="#2E7D32")
        elif directive == "SELL":
            self.lbl_signal.configure(text=f"POSITION DIRECTIVE:\n{directive}", text_color="#C62828")
        else:
            self.lbl_signal.configure(text=f"POSITION DIRECTIVE:\n{directive}", text_color="#A9A9A9")

        # Database Logging
        db_manager = DeltaFlowDBManager(db_name="deltaflow_metrics.db")
        db_manager.log_execution_signal(execution_order)

        # --- STATE FILTER GATE FOR TELEGRAM ALERTS ---
        if directive != self.last_directive:
            self.write_log(f"Signal state delta detected ({self.last_directive} -> {directive}). Routing alert...")
            
            # Telegram Alert Output Routing
            notifier = DeltaFlowTelegramNotifier(token=TELEGRAM_TOKEN, chat_id=TELEGRAM_CHAT_ID)
            notifier.send_trade_alert(execution_order)
            
            # Commit the new state variant to local memory tracking
            self.last_directive = directive
        else:
            # Keeps dashboard running cleanly every second, but blocks redundant webhooks
            self.write_log(f"Directive unchanged ({directive}). Telemetry transmission suppressed.")
        
        self.write_log(f"Execution run completed successfully. Directive: {directive} (Z: {execution_order['signal_z_score']:.2f})")


if __name__ == "__main__":
    app = DeltaFlowGUI()
    app.mainloop()