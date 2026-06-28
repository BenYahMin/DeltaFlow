"""
Project DeltaFlow - Production Predictive Model Node
Implements high-performance ARMA-GARCH time-series estimation frameworks
to forecast next-period expected asset returns and conditional volatility boundaries.
"""

import logging
import warnings
from typing import Dict, Tuple
import numpy as np
import pandas as pd
from arch import arch_model
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller

# Suppress convergence or optimization warnings from bloating terminal output streams
warnings.filterwarnings('ignore', category=UserWarning, module='statsmodels')
warnings.filterwarnings('ignore', category=FutureWarning)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("DeltaFlow.PredictiveModel")


class PredictiveModel:
    """
    Executes dynamic ARMA-GARCH econometric workflows to generate short-term market forecasts.
    
    Processing Steps:
    1. Transform raw close price vectors into percentage-scaled log returns.
    2. Confirm trend stationarity via Augmented Dickey-Fuller (ADF) tests.
    3. Estimate conditional mean trends using an autoregressive moving-average (ARMA) model.
    4. Compute conditional volatility clustering using a GARCH specification on residuals.
    5. Construct out-of-sample statistical forecasting distributions.
    """
    
    def __init__(self, data: pd.DataFrame, arima_order: Tuple[int, int, int] = (1, 0, 1), garch_p: int = 1, garch_q: int = 1):
        """
        Initializes parameter arrays for estimation blocks.
        
        Args:
            data: DataFrame possessing a datetime index and an explicit 'close' price series.
            arima_order: Structuring tuple (p, d, q) for the mean equation.
            garch_p: Lag depth configuration for conditional variance terms.
            garch_q: Lag depth configuration for structural residual innovations.
        """
        if data is None or data.empty:
            raise ValueError("Input dataset matrix reference cannot be empty or null.")
        
        if 'close' not in data.columns:
            raise ValueError("Target array allocation failure: DataFrame must contain a explicit 'close' price header.")
        
        self.data = data.copy()
        self.arima_order = arima_order
        self.garch_p = garch_p
        self.garch_q = garch_q
        
        # Internal state memory tracking slots
        self.returns: pd.Series = pd.Series(dtype=float)
        self.residuals: pd.Series = pd.Series(dtype=float)
        self.arima_result = None  
        self.garch_result = None  
        
        logger.info(f"PredictiveModel initialized securely. Active observations depth: {len(data)}")
    
    def calculate_log_returns(self) -> pd.Series:
        """
        Transforms absolute close prices into percentage-scaled log returns to ensure optimization stability.
        Multiplies output arrays by 100 to maximize decimal variance range configurations.
        """
        try:
            close_prices = self.data['close'].dropna()
            # Scaling by 100 prevents numerical optimizer underflow across econometric packages
            self.returns = (np.log(close_prices / close_prices.shift(1)) * 100.0).dropna()
            
            logger.info(f"Log returns calculated successfully. Sample depth: {len(self.returns)} intervals.")
            logger.info(f"Scaled Return Moments -> Mean: {self.returns.mean():.6f}%, Std Dev: {self.returns.std():.6f}%")
            return self.returns
        except Exception as e:
            logger.error(f"Failed to calculate log return distribution moments: {e}")
            raise
            
    def validate_stationarity(self, critical_threshold: float = 0.05) -> Dict[str, any]:
        """
        Evaluates structural stationarity properties via Augmented Dickey-Fuller checks.
        """
        try:
            if self.returns.empty:
                self.calculate_log_returns()
                
            adf_run = adfuller(self.returns, autolag='AIC')
            test_stat, p_value, n_lags, n_obs, critical_vals, _ = adf_run
            is_stationary = bool(p_value < critical_threshold)
            
            metrics = {
                'test_statistic': float(test_stat),
                'p_value': float(p_value),
                'n_lags': int(n_lags),
                'n_observations': int(n_obs),
                'is_stationary': is_stationary,
                'interpretation': 'Stationary (Unit Root Rejected)' if is_stationary else 'Non-Stationary (Unit Root Present)'
            }
            
            logger.info(f"Stationarity metrics updated: {metrics['interpretation']} | p-val: {p_value:.4f}")
            return metrics
        except Exception as e:
            logger.error(f"Augmented Dickey-Fuller routine dropped due to internal tracking error: {e}")
            raise
    
    def fit_arima(self) -> Dict[str, any]:
        """
        Estimates the conditional mean equation via an optimized ARIMA framework.
        """
        try:
            if self.returns.empty:
                self.calculate_log_returns()
            
            logger.info(f"Optimizing ARIMA{self.arima_order} parameter arrays...")
            
            model = ARIMA(self.returns, order=self.arima_order, trend='c')
            
            # FIXED: Removed method='lbfgs' to match modern statsmodels specification syntax
            self.arima_result = model.fit()
            
            self.residuals = self.arima_result.resid
            
            logger.info(f"ARIMA optimization complete. Structural Akaike criterion (AIC): {self.arima_result.aic:.2f}")
            return {
                'aic': float(self.arima_result.aic),
                'bic': float(self.arima_result.bic),
                'params': self.arima_result.params.to_dict()
            }
        except Exception as e:
            logger.error(f"Mean trajectory optimization algorithm crashed: {e}")
            raise
    
    def fit_garch(self) -> Dict[str, any]:
        """
        Estimates volatility clusters on mean residuals using an optimized GARCH model.
        """
        try:
            if self.residuals.empty:
                self.fit_arima()
            
            logger.info(f"Optimizing GARCH({self.garch_p}, {self.garch_q}) volatility fields...")
            
            # Residuals are already safely scaled by 100 via internal returns processing logic
            garch = arch_model(
                self.residuals,
                vol='Garch',
                p=self.garch_p,
                q=self.garch_q,
                dist='normal',
                rescale=False
            )
            
            self.garch_result = garch.fit(disp='off')
            last_vol_scaled = self.garch_result.conditional_volatility.iloc[-1]
            
            logger.info(f"GARCH optimization complete. Current instantaneous volatility parameter: {last_vol_scaled / 100.0:.6f}")
            return {
                'aic': float(self.garch_result.aic),
                'bic': float(self.garch_result.bic),
                'params': self.garch_result.params.to_dict()
            }
        except Exception as e:
            logger.error(f"Variance optimization algorithm failed: {e}")
            raise
    
    def forecast_next_period(self) -> Dict[str, any]:
        """
        Generates clean, 1-step ahead statistical projections, completely descaled back to nominal values.
        """
        try:
            if self.arima_result is None or self.garch_result is None:
                self.fit_arima()
                self.fit_garch()
            
            # Compute 1-step ahead conditional mean projection
            arima_forecast = self.arima_result.get_forecast(steps=1)
            forecasted_return_scaled = arima_forecast.predicted_mean.iloc[0]
            
            # Compute 1-step ahead conditional variance projection
            garch_forecast = self.garch_result.forecast(horizon=1)
            forecasted_variance_scaled = garch_forecast.variance.iloc[-1, 0]
            forecasted_vol_scaled = np.sqrt(forecasted_variance_scaled)
            
            # CRITICAL DESCALE PASSTHROUGH: Revert parameters back down to true return scale magnitudes
            forecasted_return = float(forecasted_return_scaled / 100.0)
            forecasted_volatility = float(forecasted_vol_scaled / 100.0)
            
            # Construct symmetrical 1-standard deviation distribution bands
            upper_bound = forecasted_return + forecasted_volatility
            lower_bound = forecasted_return - forecasted_volatility
            
            projections = {
                'forecasted_return': forecasted_return,
                'forecasted_volatility': forecasted_volatility,
                'upper_bound': upper_bound,
                'lower_bound': lower_bound,
                'timestamp': self.data.index[-1]
            }
            
            logger.info(f"Inference Generated -> Exp Return: {forecasted_return:.6f}, Volatility: {forecasted_volatility:.6f}")
            return projections
        except Exception as e:
            logger.error(f"Inference tracking distribution calculation failed: {e}")
            raise
    
    def fit_and_forecast(self) -> Dict[str, any]:
        """Runs the entire forecasting workflow sequentially."""
        try:
            self.calculate_log_returns()
            stationarity = self.validate_stationarity()
            arima_stats = self.fit_arima()
            garch_stats = self.fit_garch()
            forecast = self.forecast_next_period()
            
            return {
                'stationarity': stationarity,
                'arima_stats': arima_stats,
                'garch_stats': garch_stats,
                'forecast': forecast
            }
        except Exception as e:
            logger.error(f"Model forecasting pipeline broken: {e}")
            raise

    def get_model_summary(self) -> str:
        """Extracts text metrics from both models for terminal printing."""
        summary = ""
        if self.arima_result:
            summary += "\n" + "=" * 50 + "\nARIMA Core Summary Matrices\n" + "=" * 50 + "\n"
            summary += str(self.arima_result.summary())
        if self.garch_result:
            summary += "\n" + "=" * 50 + "\nGARCH Core Summary Matrices\n" + "=" * 50 + "\n"
            summary += str(self.garch_result.summary())
        return summary


if __name__ == "__main__":
    from data_ingestion import BinanceDataIngestion
    
    print("=" * 60)
    print("🔬 INITIALIZING MATHEMATICAL MODEL INFERENCE RUNNER")
    print("=" * 60)
    
    ingest_node = BinanceDataIngestion(sandbox=True)
    historical_matrix = ingest_node.fetch_ohlcv('BTC/USDT', timeframe='1h', limit=300)
    
    if not historical_matrix.empty:
        predictive_engine = PredictiveModel(historical_matrix)
        results = predictive_engine.fit_and_forecast()
        
        print("\n" + "#" * 50)
        print(" DeltaFlow Operational Mathematical Output Array:")
        print("#" * 50)
        print(f" Data Window Cutoff:          {results['forecast']['timestamp']}")
        print(f" Next-Interval Mean Return:   {results['forecast']['forecasted_return']:.6f}")
        print(f" Predicted Variance Vol:      {results['forecast']['forecasted_volatility']:.6f}")
        print(f" Volatility Confidence Span:  [{results['forecast']['lower_bound']:.6f}, {results['forecast']['upper_bound']:.6f}]")
    else:
        print("❌ Ingestion pipeline offline. Diagnostics halted.")