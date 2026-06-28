"""
Project DeltaFlow - Production Data Ingestion Node
Manages historical and real-time market data retrieval from Binance via CCXT.
 Optimized for high-frequency interval cycle parsing and strict rate-limiting.
"""

import logging
from typing import Dict, List, Optional
import ccxt
import pandas as pd

# Configure structured telemetry logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("DeltaFlow.DataIngestion")


class BinanceDataIngestion:
    """Fetches, structures, and validates multi-symbol OHLCV telemetry streams from Binance."""
    
    def __init__(self, exchange_name: str = 'binance', sandbox: bool = False):
        """
        Initializes the low-level CCXT exchange wrapper.
        
        Args:
            exchange_name: Low-level ID targeting the CCXT class (default: 'binance')
            sandbox: Toggles testnet access keys deployment flags (default: False)
        """
        self.exchange_name = exchange_name
        
        # Instantiate low-level drivers with non-blocking built-in token-bucket rate limits
        if not hasattr(ccxt, exchange_name):
            raise AttributeError(f"Requested node driver '{exchange_name}' is not integrated into CCXT.")
            
        self.exchange = getattr(ccxt, exchange_name)({'enableRateLimit': True})
        
        if sandbox:
            if hasattr(self.exchange, 'set_sandbox_mode'):
                self.exchange.set_sandbox_mode(True)
                logger.info(f"⚡ Sandbox network simulation protocols active for {exchange_name}")
            else:
                logger.warning(f"⚠️ Sandboxed execution is not supported by backend driver: {exchange_name}")
        
        logger.info(f"📡 Decoupled telemetry pipeline active for node array: {exchange_name.upper()}")
    
    def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str = '1h',
        limit: int = 500,
        since: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Queries exchange endpoints for chronological candlestick data frames.
        
        Args:
            symbol: Target financial instrument (e.g., 'BTC/USDT')
            timeframe: Temporal resolution code ('1m', '5m', '1h', '1d')
            limit: Geometric capacity matrix depth (max 1000 candles per bucket)
            since: Epoch tracking millisecond timestamp marker
            
        Returns:
            Clean indexed Pandas DataFrame containing [open, high, low, close, volume]
        """
        try:
            logger.info(f"Requesting {timeframe} matrix vectors for instrument {symbol} (depth={limit})")
            
            # Fire outward API request wrapper
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, since=since, limit=limit)
            
            if not ohlcv:
                logger.warning(f"Null telemetry array intercepted from stream allocation on symbol: {symbol}")
                return pd.DataFrame()
            
            # Pack array allocations into standard pandas memory frame structures
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            
            # Transform millisecond unix entries into UTC-aware Timestamp indices
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms', utc=True)
            df.set_index('timestamp', inplace=True)
            
            # Coerce numeric objects explicitly to prevent string blockages inside ARMA arrays
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Wipe dangling fragments or unpopulated candle horizons
            df.dropna(inplace=True)
            
            logger.info(f"Successfully processed matrix allocations: {len(df)} candles for {symbol}")
            return df
        
        except ccxt.ExchangeError as e:
            logger.error(f"Inference boundary failure. Exchange logic refusal details: {e}")
            raise
        except ccxt.NetworkError as e:
            logger.error(f"Transport layer socket error encountered on outward request pipeline: {e}")
            raise
        except Exception as e:
            logger.error(f"Catastrophic anomaly intercepted inside ingestion lifecycle parsing operations: {e}")
            raise
    
    def fetch_multiple_symbols(
        self,
        symbols: List[str],
        timeframe: str = '1h',
        limit: int = 500
    ) -> Dict[str, pd.DataFrame]:
        """
        Executes structural batch fetching configurations against instrument arrays.
        
        Args:
            symbols: Target string array representing pairs list
            timeframe: Temporal step frequency
            limit: Matrix row allocation constraints
        """
        data_collection: Dict[str, pd.DataFrame] = {}
        for symbol in symbols:
            try:
                data_collection[symbol] = self.fetch_ohlcv(symbol, timeframe, limit)
            except Exception as e:
                logger.error(f"Batch routing skipped degraded structural matrix asset '{symbol}': {e}")
                continue
        
        return data_collection
    
    def get_available_symbols(self) -> List[str]:
        """
        Safely loads current market specifications dictionaries to pull verified strings.
        
        Returns:
            List containing active trading parameters tickers
        """
        try:
            # Force CCXT to sync and cache exchange configurations securely first
            self.exchange.load_markets()
            symbols = list(self.exchange.symbols)
            logger.info(f"Discovered {len(symbols)} active market definitions across exchange nodes.")
            return symbols
        except Exception as e:
            logger.error(f"Failed to extract current structural metadata definitions: {e}")
            raise
    
    def validate_symbol(self, symbol: str) -> bool:
        """
        Validates token pair definitions before mounting pipeline execution threads.
        
        Args:
            symbol: Character array targeted for verification checks
        """
        try:
            if not self.exchange.markets:
                self.exchange.load_markets()
            return symbol in self.exchange.symbols
        except Exception as e:
            logger.error(f"Validation telemetry pipeline failure checking asset target context: {e}")
            return False


if __name__ == "__main__":
    # Internal Unit Test Runner Block
    print("=" * 60)
    print("🔬 RUNNING DIAGNOSTIC TELEMETRY CAPTURE TESTS")
    print("=" * 60)
    
    ingestion_node = BinanceDataIngestion(sandbox=True)
    
    # Verify symbol validations are operating cleanly
    target_pair = 'BTC/USDT'
    if ingestion_node.validate_symbol(target_pair):
        print(f"✅ Target validation asset confirmation tracking clear: {target_pair}")
        test_df = ingestion_node.fetch_ohlcv(target_pair, timeframe='1h', limit=5)
        print(f"\nCaptured Frame Array Dimensions: {test_df.shape}")
        print(test_df.head(2))
    else:
        print(f"❌ Failed to locate market tracking metadata for target payload sequence.")