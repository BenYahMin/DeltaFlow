"""
Project DeltaFlow - Ultra-Fast-Cycle Pipeline Scheduler (Stress-Test Mode)
Triggers the inference engine sequentially every 1 second.
"""

import time
from datetime import datetime, timedelta
import os
import subprocess
import sys

def run_deltaflow_clock():
    print("=" * 60)
    print("⏰ DELTAFLOW CRON-SCHEDULER ENGINE DAEMON ACTIVATED (1s INTERVAL)")
    print(f"System Launch Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    python_interpreter = sys.executable
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pipeline_script = os.path.join(script_dir, "run_pipeline.py")
    
    while True:
        try:
            # Strict 1-second interval definition
            seconds_to_wait = 1.0
            next_run_time = datetime.now() + timedelta(seconds=seconds_to_wait)
            
            print(f"\n⏳ Pipeline sleeping for {seconds_to_wait:.1f} second...")
            print(f"🎯 Target Next Execution Window: {next_run_time.strftime('%H:%M:%S')}")
            
            # High-precision sleep block
            time.sleep(seconds_to_wait)
            
            print("\n🔔 Interval boundary detected! Executing Inference Pipeline...")
            
            # Execute run_pipeline.py as an isolated subprocess
            result = subprocess.run(
                [python_interpreter, pipeline_script],
                capture_output=False,
                text=True
            )
            
            if result.returncode == 0:
                print("✅ Cycle run handled successfully. Re-arming scheduler locks.")
            else:
                print(f"⚠️ Warning: Pipeline subprocess exited with error code {result.returncode}")
                
        except KeyboardInterrupt:
            print("\n🛑 Scheduler daemon gracefully terminated by user request. Exiting.")
            break
        except Exception as e:
            print(f"\n❌ Critical breakdown in scheduling loop: {e}")
            print("Restarting cycle tracking in 10 seconds...")
            time.sleep(10)

if __name__ == "__main__":
    run_deltaflow_clock()