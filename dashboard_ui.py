"""
Project DeltaFlow - Front-End Visual Interface Node
Provides a dark-mode graphical user interface using CustomTkinter.
Monitors database metric partitions and controls background thread daemons safely.
"""

import logging
import os
import sys
import tkinter as tk
import customtkinter as ctk
import pandas as pd
from worker_loop import DeltaFlowExecutionDaemon
from database_manager import DeltaFlowDBManager

# Set system-wide styling standards
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("DeltaFlow.UI")


class DeltaFlowDashboard(ctk.CTk):
    """Production desktop user interface for real-time model auditing."""

    def __init__(self, daemon_node: DeltaFlowExecutionDaemon):
        super().__init__()
        self.daemon = daemon_node
        self.db_manager = DeltaFlowDBManager()
        
        # Configure application window constraints
        self.title("Project DeltaFlow - Quantitative Analytics Terminal")
        self.geometry("1100x650")
        self.minsize(950, 500)
        
        self._build_layout_grid()
        self._initialize_system_states()
        
        # Start the database visual polling loop
        self.refresh_metrics_grid()

    def _build_layout_grid(self):
        """Constructs structural interface positioning widgets."""
        # Main Layout Configuration: Left sidebar for controls, right frame for data tables
        self.grid_columnconfigure(0, weight=1, minsize=260)
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(0, weight=1)

        # ------------------ LEFT SIDEBAR FRAME ------------------
        self.sidebar_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="#1A1C1E")
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        # Module Brand Title
        self.brand_label = ctk.CTkLabel(
            self.sidebar_frame, text="DELTAFLOW", 
            font=ctk.CTkFont(size=24, weight="bold", family="Helvetica")
        )
        self.brand_label.grid(row=0, column=0, padx=20, pady=(30, 10), sticky="w")
        
        self.sub_label = ctk.CTkLabel(
            self.sidebar_frame, text="ARMA-GARCH Asset Engine", 
            font=ctk.CTkFont(size=12, slant="italic"), text_color="#A1A8B0"
        )
        self.sub_label.grid(row=1, column=0, padx=20, pady=(0, 30), sticky="w")

        # System Status Status Readouts
        self.status_box = ctk.CTkFrame(self.sidebar_frame, fg_color="#26292B", corner_radius=8)
        self.status_box.grid(row=2, column=0, padx=15, pady=10, sticky="ew")
        
        self.status_title = ctk.CTkLabel(self.status_box, text="System Core Daemon Status:", font=ctk.CTkFont(size=11, weight="bold"))
        self.status_title.pack(padx=10, pady=(8, 2), anchor="w")
        
        self.status_value = ctk.CTkLabel(self.status_box, text="ACTIVE", text_color="#2ECC71", font=ctk.CTkFont(size=14, weight="bold"))
        self.status_value.pack(padx=10, pady=(0, 8), anchor="w")

        # System Operational Control Interfaces
        self.btn_stop = ctk.CTkButton(
            self.sidebar_frame, text="Stop Core Worker Thread", 
            fg_color="#C0392B", hover_color="#962D22", command=self._action_stop_daemon
        )
        self.btn_stop.grid(row=3, column=0, padx=15, pady=(30, 10), sticky="ew")
        
        self.btn_start = ctk.CTkButton(
            self.sidebar_frame, text="Start Core Worker Thread", 
            fg_color="#27AE60", hover_color="#1E8449", command=self._action_start_daemon
        )
        self.btn_start.grid(row=4, column=0, padx=15, pady=10, sticky="nwe")

        # Footer Credits
        self.footer_label = ctk.CTkLabel(self.sidebar_frame, text="Status Check: 1s Fast-Cycle Mode", font=ctk.CTkFont(size=10), text_color="#565D63")
        self.footer_label.grid(row=5, column=0, padx=20, pady=20, sticky="s")

        # ------------------ RIGHT WORKSPACE PANEL ------------------
        self.workspace_frame = ctk.CTkFrame(self, fg_color="#121314")
        self.workspace_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.workspace_frame.grid_columnconfigure(0, weight=1)
        self.workspace_frame.grid_rowconfigure(1, weight=1)

        # Panel Section Header
        self.table_header = ctk.CTkLabel(
            self.workspace_frame, text="Persistent Metric Audits History", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.table_header.grid(row=0, column=0, padx=10, pady=(10, 15), sticky="w")

        # Scrollable Frame to behave as our dynamic logs table grid
        self.table_scroll_container = ctk.CTkScrollableFrame(self.workspace_frame, fg_color="#1A1C1E", corner_radius=6)
        self.table_scroll_container.grid(row=1, column=0, sticky="nsew")

    def _initialize_system_states(self):
        """Launches running loops or synchronizes background core hooks on start."""
        logger.info("Initializing active daemon hooks via graphical interface thread setup...")
        self.daemon.start_daemon()
        self._update_status_display(True)

    def _update_status_display(self, is_active: bool):
        """Modifies operational text readouts based on running parameter flags."""
        if is_active:
            self.status_value.configure(text="OPERATIONAL", text_color="#2ECC71")
        else:
            self.status_value.configure(text="DISCONNECTED / STANDBY", text_color="#E74C3C")

    def _action_stop_daemon(self):
        """User button click action handler to turn off background tasks."""
        logger.info("GUI event trigger received: Requesting backend daemon disconnect.")
        self.daemon.stop_daemon()
        self._update_status_display(False)

    def _action_start_daemon(self):
        """User button click action handler to spin up background loops."""
        logger.info("GUI event trigger received: Spawning background engine arrays.")
        self.daemon.start_daemon()
        self._update_status_display(True)

    def refresh_metrics_grid(self):
        """Queries local storage allocations and renders rows into the table workspace."""
        # Pull past logs using your existing Database module
        df = self.db_manager.fetch_historical_logs(limit=15)
        
        # Strip preexisting widgets from the scroll canvas to reload fresh metrics rows
        for widget in self.table_scroll_container.winfo_children():
            widget.destroy()

        if df.empty:
            empty_lbl = ctk.CTkLabel(self.table_scroll_container, text="No metrics currently stored inside local tracking records.", font=ctk.CTkFont(slant="italic"))
            empty_lbl.pack(padx=20, pady=40)
        else:
            # Table Header Row
            headers = ["ID", "Timestamp (UTC)", "Price", "Z-Score", "Directive", "Regime Context"]
            header_frame = ctk.CTkFrame(self.table_scroll_container, fg_color="#26292B", corner_radius=4)
            header_frame.pack(fill="x", padx=5, pady=2)
            
            # Draw header structural grid
            header_frame.columnconfigure(0, weight=1)
            header_frame.columnconfigure(1, weight=3)
            header_frame.columnconfigure(2, weight=2)
            header_frame.columnconfigure(3, weight=2)
            header_frame.columnconfigure(4, weight=2)
            header_frame.columnconfigure(5, weight=3)

            for col_idx, col_name in enumerate(headers):
                lbl = ctk.CTkLabel(header_frame, text=col_name, font=ctk.CTkFont(size=11, weight="bold"), anchor="w")
                lbl.grid(row=0, column=col_idx, padx=10, pady=6, sticky="w")

            # Render data rows dynamically
            for row_idx, data_row in df.iterrows():
                row_frame = ctk.CTkFrame(self.table_scroll_container, fg_color="transparent")
                row_frame.pack(fill="x", padx=5, pady=1)
                
                row_frame.columnconfigure(0, weight=1)
                row_frame.columnconfigure(1, weight=3)
                row_frame.columnconfigure(2, weight=2)
                row_frame.columnconfigure(3, weight=2)
                row_frame.columnconfigure(4, weight=2)
                row_frame.columnconfigure(5, weight=3)

                # Set color targets matching asset position strategies
                directive = str(data_row.get('position_directive', 'HOLD')).upper()
                text_color = "#2ECC71" if directive == "BUY" else "#E74C3C" if directive == "SELL" else "#FFFFFF"

                # Parse specific string parameters cleanly
                ts_str = str(data_row.get('timestamp', ''))[:19] # Truncate timestamps for table spacing
                
                fields = [
                    str(data_row.get('id', '')),
                    ts_str,
                    f"${float(data_row.get('current_price', 0.0)):,.2f}",
                    f"{float(data_row.get('signal_z_score', 0.0)):.4f}",
                    directive,
                    str(data_row.get('market_regime', ''))
                ]

                for col_idx, text_val in enumerate(fields):
                    cell_color = text_color if col_idx == 4 else "#E2E8F0"
                    font_style = ctk.CTkFont(size=11, weight="bold") if col_idx == 4 else ctk.CTkFont(size=11)
                    
                    cell_lbl = ctk.CTkLabel(row_frame, text=text_val, font=font_style, text_color=cell_color, anchor="w")
                    cell_lbl.grid(row=0, column=col_idx, padx=10, pady=4, sticky="w")
                
                # Draw a subtle separator line underneath the row
                sep = ctk.CTkFrame(self.table_scroll_container, height=1, fg_color="#2D3135")
                sep.pack(fill="x", padx=5, pady=1)

        # Re-schedule this function to loop again after 3000 milliseconds (3 seconds)
        self.after(3000, self.refresh_metrics_grid)

    def destroy(self):
        """Safely catches application exit calls to shutdown background pipelines cleanly."""
        logger.info("UI window close event registered. Stopping application threads gracefully...")
        self.daemon.stop_daemon()
        super().destroy()


if __name__ == "__main__":
    print("=" * 60)
    # Instantiate background loop controller node framework
    daemon = DeltaFlowExecutionDaemon()
    
    print("🎨 STARTING DELTAFLOW GRAPHICAL CORE VIEW INTERFACE")
    print("=" * 60)
    
    # Hand off control directly to our frontend main loop thread pool
    app_window = DeltaFlowDashboard(daemon)
    try:
        app_window.mainloop()
    except KeyboardInterrupt:
        logger.info("Keyboard break logged. Dismounting engine allocations.")
        daemon.stop_daemon()
        sys.exit(0)