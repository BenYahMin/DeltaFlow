"""
Project DeltaFlow - Automated Fast-Cycle Worker Loop
Spawns an isolated background daemon thread that synchronizes execution 
precisely with historical hourly candle completion windows.
"""

import logging
import sys
import time
import threading
from datetime import datetime, timedelta, timezone
from run_pipeline import run_deltaflow_pipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("DeltaFlow.Worker")


class DeltaFlowExecutionDaemon:
    """Orchestrates autonomous timing cycles and isolates execution loops."""

    def __init__(self):
        self._running = False
        self._worker_thread = None

    def _calculate_seconds_to_next_hour(self) -> float:
        """
        Calculates the precise floating-point duration required to reach the 
        exact start of the next chronological hour candle block.
        """
        now = datetime.now(timezone.utc)
        next_hour = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
        delta_seconds = (next_hour - now).total_seconds()
        
        # Add a subtle 2-second structural buffer to guarantee that the 
        # exchange server has fully completed printing the final candle tick.
        return delta_seconds + 2.0

    def _loop_executor(self):
        """Internal target loop running safely within the background thread context."""
        logger.info("Background thread loop entered target routine state.")
        
        # Instantly run a primary initialization trace to verify all nodes on launch
        logger.info("Executing pipeline diagnostic trace on worker initialization...")
        try:
            run_deltaflow_pipeline()
        except Exception as startup_err:
            logger.error(f"Initial worker trace encountered error parameters: {startup_err}")

        while self._running:
            sleep_duration = self._calculate_seconds_to_next_hour()
            target_time = datetime.now(timezone.utc) + timedelta(seconds=sleep_duration)
            
            logger.info(
                f"DeltaFlow Engine resting. Next synchronized execution cycle scheduled for: "
                f"{target_time.strftime('%Y-%m-%d %H:%M:%S')} UTC (Sleeping for {sleep_duration:.2f}s)"
            )
            
            # Step down sleep intervals dynamically into small check increments 
            # so the engine responds instantly if a shutdown request is flagged.
            slept = 0.0
            while slept < sleep_duration:
                if not self._running:
                    break
                time.sleep(1.0)
                slept += 1.0

            if not self._running:
                break

            logger.info("Candle boundary horizon detected. Initiating cycle iteration...")
            try:
                run_deltaflow_pipeline()
                logger.info("Cycle iteration processed successfully. Re-entering synchronized sleep state.")
            except Exception as iteration_error:
                logger.error(f"Worker iteration stalled during runtime execution: {iteration_error}")
                logger.info("Insulating pipeline structure. Proceeding to next schedule block.")

    def start_daemon(self):
        """Spawns and safely provisions the background background loop worker."""
        if self._running:
            logger.warning("DeltaFlow execution worker is already operating inside this workspace.")
            return

        logger.info("Spawning structural architecture threads for pipeline loop...")
        self._running = True
        self._worker_thread = threading.Thread(target=self._loop_executor, name="DeltaFlowDaemon")
        self._worker_thread.daemon = True
        self._worker_thread.start()
        logger.info("DeltaFlow background worker thread launched successfully.")

    def stop_daemon(self):
        """Gracefully signs off running parameters and disconnects threads."""
        if not self._running:
            return

        logger.info("Initiating structural disconnect requests for background threads...")
        self._running = False
        if self._worker_thread:
            self._worker_thread.join(timeout=5.0)
        logger.info("DeltaFlow background runtime engine cleanly stopped.")


if __name__ == "__main__":
    print("=" * 60)
    print("🛸 DELTAFLOW CONTINUOUS INFRASTRUCTURE DAEMON RUNNER")
    print("=" * 60)
    
    daemon_engine = DeltaFlowExecutionDaemon()
    
    try:
        daemon_engine.start_daemon()
        
        # Keep the main interface alive listening to active keyboard cancellation keys
        while True:
            time.sleep(0.5)
            
    except KeyboardInterrupt:
        print("\n" + "═" * 60)
        print("🛑 TERMINATION COMMAND DETECTED. SAFELY SHUTTING DOWN PIPELINE...")
        print("═" * 60)
        daemon_engine.stop_daemon()
        logger.info("System terminal handle safely terminated.")
        sys.exit(0)