"""
Project DeltaFlow - Executable Workspace Usage Guide
Run this script directly in VS Code to print system operational commands.
"""

import os
import sys

def print_guide():
    # Capture absolute path context for clean visual rendering
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    guide_text = f"""
============================================================
🛸 PROJECT DELTAFLOW - QUANTITATIVE INFRASTRUCTURE GUIDE
============================================================

[1] SYSTEM ARCHITECTURE COMPONENT MAP
------------------------------------------------------------
• predictive_model.py  -> Core mathematical engine fitting ARIMA-GARCH.
• database_manager.py  -> SQLite interface layer tracking historical metrics.
• signal_generator.py  -> Translates distribution forecasts into Z-score signals.
• run_pipeline.py      -> Sequential orchestrator running a single execution pass.
• worker_loop.py       -> Autonomous background daemon with zero clock drift.
• dashboard_ui.py      -> Modern CustomTkinter dark-mode desktop workspace.
• test_deltaflow.py    -> Self-contained QA test runner validating math/storage.

[2] PRODUCTION RUNTIME COMMANDS (FROM WORKSPACE ROOT)
------------------------------------------------------------
Your current execution workspace directory context:
📍 {current_dir}

To execute these tasks, select the target file inside VS Code 
and click the 'Run Python File' play button in the top right.

A. Launch the Complete Visual Terminal Workspace (Recommended)
   -> Run target: dashboard_ui.py
   Action: Spawns the dark-mode desktop view, updates data tables 
           live every 3 seconds, and provisions background workers.

B. Run the Continuous Headless Engine Daemon
   -> Run target: worker_loop.py
   Action: Locks down a command-line loop that sleeps until the 
           exact boundary tick of the next hourly market candle.

C. Validate System Integrity via the QA Test Suite
   -> Run target: test_deltaflow.py
   Action: Instantly spins up simulated matrices, tests model 
           convergence, and clears system file locks cleanly.

[3] STORAGE REPOSITORIES & VOLATILITY DATA
------------------------------------------------------------
• SQLite Database Partition Destination:
  📁 {os.path.join(current_dir, 'deltaflow_metrics.db')}
  
• Real-Time Telegram Monitoring:
  Dispatches out-of-sample statistical predictions and active
  position strategies ('HOLD', 'BUY', 'SELL') straight to your client.

============================================================
Engine Status: Stable | Operational Base: Juja, Kenya (2026)
============================================================
"""
    print(guide_text)

if __name__ == "__main__":
    print_guide()