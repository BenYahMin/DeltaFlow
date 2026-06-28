"""
Project DeltaFlow - Production Notification Node
Routes high-priority risk-normalized quantitative signals to Telegram.
Utilizes standard standard library 'urllib' calls to maximize network performance.
"""

import json
import logging
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from typing import Dict, Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("DeltaFlow.Notifier")


class DeltaFlowTelegramNotifier:
    """Manages secure web communication hooks targeting downstream Telegram interfaces."""

    def __init__(self, token: str, chat_id: str):
        """
        Initializes target bot configurations.

        Args:
            token: Production authorization string issued by BotFather.
            chat_id: Destination account/channel parameter identifier.
        """
        self.token = token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{token}/sendMessage"
        logger.info("Telegram notification node loaded into pipeline topology.")

    def send_trade_alert(self, execution_order: Dict[str, Any]) -> bool:
        """
        Formats quant metadata fields into structural markdown to route alerts.

        Args:
            execution_order: Metric parameters payload from your SignalGenerator instance.

        Returns:
            Boolean performance flag reporting transmission success status.
        """
        # Defensively extract values to avoid crashing loops during critical signal updates
        directive = str(execution_order.get('position_directive', 'HOLD')).upper()
        z_score = float(execution_order.get('signal_z_score', 0.0))
        spot_price = execution_order.get('current_price')
        tp_price = execution_order.get('take_profit_price')
        sl_price = execution_order.get('stop_loss_price')
        regime = str(execution_order.get('market_regime', 'NORMAL_VOLATILITY'))
        
        # Determine emoji indicator based on target system directive
        emoji_node = "🟢" if directive == "BUY" else "🔴" if directive == "SELL" else "⚪"
        
        # Build markdown text parameters
        message_text = (
            f"⚡ *PROJECT DELTAFLOW SIGNAL TRACE* ⚡\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🎯 *Directive:* {emoji_node} `{directive}`\n"
            f"📊 *Signal Z-Score:* `{z_score:.4f}`\n"
            f"💰 *Current Spot:* `{f'${spot_price:,.2f}' if spot_price else 'N/A'}`\n"
            f"📈 *Take-Profit:* `{f'${tp_price:,.2f}' if tp_price else 'N/A'}`\n"
            f"📉 *Stop-Loss:* `{f'${sl_price:,.2f}' if sl_price else 'N/A'}`\n"
            f"🌐 *Regime context:* `{regime}`\n"
            f"⏰ *Timestamp:* `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC`\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🛠️ _System status: 1s Fast-Cycle Active_"
        )

        payload = {
            "chat_id": self.chat_id,
            "text": message_text,
            "parse_mode": "Markdown"
        }

        try:
            # Encode JSON structures securely to prevent transport layers fragmentation
            encoded_data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(
                self.base_url, 
                data=encoded_data, 
                headers={'Content-Type': 'application/json'}
            )
            
            # Fire low-level outbound payload transmission across network sockets
            with urllib.request.urlopen(req, timeout=5.0) as response:
                response_payload = json.loads(response.read().decode('utf-8'))
                
                if response_payload.get("ok"):
                    logger.info("Telemetric execution alert successfully routed downstream to Telegram client.")
                    return True
                else:
                    logger.warning(f"Telegram API application refusal: {response_payload.get('description')}")
                    return False

        except urllib.error.HTTPError as http_error:
            # Handles issues like a bad chat_id, missing bot permissions, or unescaped symbols
            error_response = http_error.read().decode('utf-8')
            logger.error(f"Network transport refusal (HTTP {http_error.code}): {error_response}")
            return False
        except Exception as general_error:
            logger.error(f"Outbound pipeline communications array structural breakdown: {general_error}")
            return False


if __name__ == "__main__":
    print("=" * 60)
    print("🔬 INITIALIZING NOTIFICATION INTEGRATION DRY RUN")
    print("=" * 60)
    
    # Instantiate node with standard mock credentials for script testing validation
    mock_notifier = DeltaFlowTelegramNotifier(token="123456:MockTokenXYZ", chat_id="987654321")
    
    # Construct complete mock signal data layout map
    mock_order = {
        'position_directive': "BUY",
        'signal_z_score': 1.8421,
        'current_price': 65850.25,
        'take_profit_price': 67100.00,
        'stop_loss_price': 64900.00,
        'market_regime': "NORMAL_VOLATILITY"
    }
    
    print("\n[Previewing Rendered Markdown Output Summary]:")
    print("-" * 50)
    # Simulate extraction mechanics cleanly inside console out
    print(f"🎯 Directive Trace: {mock_order['position_directive']} | score: {mock_order['signal_z_score']:.4f}")
    print("-" * 50)
    
    # Attempting delivery will gracefully log an HTTP 404/401 failure since the token is a mock string
    print("\nExecuting outward transmission test (Expect authorization failure log):")
    mock_notifier.send_trade_alert(mock_order)