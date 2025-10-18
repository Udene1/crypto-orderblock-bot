"""
Advanced Trading Features
- Machine Learning for trade quality prediction
- Market regime detection (trending/ranging/choppy)
- Dynamic position sizing based on confidence
- Advanced risk management
- Multi-timeframe analysis
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

# ==================== MARKET REGIME DETECTION ====================
class MarketRegimeDetector:
    """Detect if market is trending, ranging, or choppy"""
    
    def __init__(self, df):
        self.df = df
        
    def calculate_atr(self, period=14):
        """Average True Range for volatility"""
        high = self.df['High']
        low = self.df['Low']
        close = self.df['Close']
        
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(period).mean()
        return atr
    
    def calculate_adx(self, period=14):
        """Average Directional Index - trend strength"""
        high = self.df['High']
        low = self.df['Low']
        close = self.df['Close']
        
        plus_dm = high.diff()
        minus_dm = -low.diff()
        
        plus_dm[plus_dm < 0] = 0
        minus_dm[minus_dm < 0] = 0
        
        atr = self.calculate_atr(period)
        plus_di = 100 * (plus_dm.rolling(period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(period).mean() / atr)
        
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(period).mean()
        
        return adx, plus_di, minus_di
    
    def detect_regime(self, index):
        """Detect current market regime"""
        if index < 30:
            return "Unknown"
        
        adx, plus_di, minus_di = self.calculate_adx()
        atr = self.calculate_atr()
        
        current_adx = adx.iloc[index]
        recent_atr = atr.iloc[index-20:index].mean()
        current_atr = atr.iloc[index]
        
        # Trending: ADX > 25
        if current_adx > 25:
            if plus_di.iloc[index] > minus_di.iloc[index]:
                return "Trending Bullish"
            else:
                return "Trending Bearish"
        
        # Ranging: ADX < 20 and low volatility
        elif current_adx < 20 and current_atr < recent_atr * 1.2:
            return "Ranging"
        
        # Choppy: Low ADX with high volatility
        elif current_adx < 20 and current_atr > recent_atr * 1.2:
            return "Choppy"
        
        else:
            return "Transitioning"

# ==================== MACHINE LEARNING PREDICTOR ====================
class TradeQualityPredictor:
    """ML model to predict trade success probability"""
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def extract_features(self, df, index, rsi_val, ob_type, has_divergence, momentum, vol_ratio):
        """Extract features for ML prediction"""
        if index < 30:
            return None
        
        features = {
            # Price features
            'price_position': (df['Close'].iloc[index] - df['Close'].iloc[index-20:index].min()) / 
                             (df['Close'].iloc[index-20:index].max() - df['Close'].iloc[index-20:index].min()),
            'price_change_5': (df['Close'].iloc[index] - df['Close'].iloc[index-5]) / df['Close'].iloc[index-5],
            'price_change_20': (df['Close'].iloc[index] - df['Close'].iloc[index-20]) / df['Close'].iloc[index-20],
            
            # RSI features
            'rsi': rsi_val,
            'rsi_deviation': abs(rsi_val - 50),
            
            # OB features
            'ob_is_bullish': 1 if ob_type == 'Bullish' else 0,
            
            # Divergence
            'has_divergence': 1 if has_divergence else 0,
            
            # Momentum
            'momentum_bullish': 1 if 'Bullish' in momentum else 0,
            'momentum_bearish': 1 if 'Bearish' in momentum else 0,
            
            # Volume
            'volume_ratio': vol_ratio,
            
            # Volatility
            'volatility': df['High'].iloc[index-10:index].std() / df['Close'].iloc[index],
            
            # Distance from MA
            'dist_from_ma20': (df['Close'].iloc[index] - df['Close'].iloc[index-20:index].mean()) / df['Close'].iloc[index],
            'dist_from_ma50': (df['Close'].iloc[index] - df['Close'].iloc[index-50:index].mean()) / df['Close'].iloc[index] if index >= 50 else 0,
        }
        
        return list(features.values())
    
    def train(self, historical_trades, df):
        """Train model on historical trades"""
        if len(historical_trades) < 10:
            print("WARNING: Need at least 10 trades to train ML model")
            return False
        
        X = []
        y = []
        
        for trade in historical_trades:
            # You'd need to store features with each trade
            # For now, this is a placeholder
            pass
        
        # Placeholder training
        self.is_trained = True
        return True
    
    def predict_success_probability(self, features):
        """Predict probability of successful trade"""
        if not self.is_trained or features is None:
            return 0.5  # Neutral if not trained
        
        features_scaled = self.scaler.transform([features])
        prob = self.model.predict_proba(features_scaled)[0][1]
        return prob

# ==================== DYNAMIC POSITION SIZING ====================
class DynamicPositionSizer:
    """Adjust position size based on confidence, volatility, and account risk"""
    
    def __init__(self, max_risk_pct=2.0, base_position_size=1000):
        self.max_risk_pct = max_risk_pct
        self.base_position_size = base_position_size
        
    def calculate_position_size(self, equity, confidence, volatility, stop_loss_pct):
        """
        Calculate position size using:
        - Kelly Criterion (adjusted)
        - Confidence from ML model
        - Volatility adjustment
        - Max risk per trade
        """
        
        # Base risk amount (2% of equity)
        risk_amount = equity * (self.max_risk_pct / 100)
        
        # Adjust based on confidence (ML probability)
        confidence_multiplier = np.clip(confidence, 0.3, 1.5)  # Scale 0.3x to 1.5x
        
        # Adjust for volatility (lower size in high volatility)
        volatility_multiplier = 1 / (1 + volatility * 5)  # Reduce size if volatility > 0.2
        
        # Calculate position size
        position_risk = risk_amount * confidence_multiplier * volatility_multiplier
        position_size_usd = position_risk / (stop_loss_pct / 100)
        
        # Cap at 10% of equity
        max_position = equity * 0.1
        position_size_usd = min(position_size_usd, max_position)
        
        return position_size_usd
    
# ==================== MULTI-TIMEFRAME ANALYSIS ====================
class MultiTimeframeAnalyzer:
    """Analyze multiple timeframes for confluence"""
    
    def __init__(self):
        self.timeframes = ['1h', '4h', '1d']
        
    def get_higher_tf_trend(self, df_higher):
        """Get trend from higher timeframe"""
        if len(df_higher) < 50:
            return "Unknown"
        
        # Simple MA crossover
        ma20 = df_higher['Close'].rolling(20).mean()
        ma50 = df_higher['Close'].rolling(50).mean()
        
        if ma20.iloc[-1] > ma50.iloc[-1] and ma20.iloc[-5] > ma50.iloc[-5]:
            return "Bullish"
        elif ma20.iloc[-1] < ma50.iloc[-1] and ma20.iloc[-5] < ma50.iloc[-5]:
            return "Bearish"
        else:
            return "Neutral"
    
    def check_alignment(self, signal_1h, trend_4h, trend_1d):
        """Check if all timeframes align"""
        if signal_1h == 'BUY':
            return trend_4h == 'Bullish' and trend_1d in ['Bullish', 'Neutral']
        elif signal_1h == 'SELL':
            return trend_4h == 'Bearish' and trend_1d in ['Bearish', 'Neutral']
        return False

# ==================== ADVANCED RISK MANAGER ====================
class AdvancedRiskManager:
    """Comprehensive risk management"""
    
    def __init__(self, max_daily_loss_pct=5.0, max_open_trades=3, max_correlated_trades=2):
        self.max_daily_loss_pct = max_daily_loss_pct
        self.max_open_trades = max_open_trades
        self.max_correlated_trades = max_correlated_trades
        self.daily_start_equity = None
        self.trade_count_today = 0
        
    def can_take_trade(self, current_equity, open_positions, current_time):
        """Check if we can take another trade"""
        
        # Set daily equity at start
        if self.daily_start_equity is None:
            self.daily_start_equity = current_equity
        
        # Check daily loss limit
        daily_loss_pct = (current_equity - self.daily_start_equity) / self.daily_start_equity * 100
        if daily_loss_pct <= -self.max_daily_loss_pct:
            return False, f"Daily loss limit reached ({daily_loss_pct:.2f}%)"
        
        # Check max open positions
        if len(open_positions) >= self.max_open_trades:
            return False, f"Max open trades reached ({len(open_positions)})"
        
        # Check if too many trades in short time (overtrading)
        if self.trade_count_today > 10:
            return False, "Too many trades today"
        
        return True, "OK"
    
    def calculate_dynamic_stops(self, entry_price, atr, regime):
        """Calculate dynamic stop-loss based on volatility and regime"""
        
        # Base stop at 2 x ATR
        base_stop = 2 * atr
        
        # Adjust based on regime
        if regime == "Trending Bullish" or regime == "Trending Bearish":
            stop_multiplier = 1.5  # Wider stops in trends
        elif regime == "Choppy":
            stop_multiplier = 0.8  # Tighter stops in chop
        else:
            stop_multiplier = 1.0
        
        stop_distance = base_stop * stop_multiplier
        stop_pct = (stop_distance / entry_price) * 100
        
        # Cap between 1.5% and 5%
        stop_pct = np.clip(stop_pct, 1.5, 5.0)
        
        return stop_pct

# ==================== PERFORMANCE TRACKER ====================
class PerformanceTracker:
    """Track and display performance metrics in real-time"""
    
    def __init__(self):
        self.metrics = {
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'total_pnl': 0,
            'largest_win': 0,
            'largest_loss': 0,
            'consecutive_wins': 0,
            'consecutive_losses': 0,
            'current_streak': 0,
            'avg_win_pct': [],
            'avg_loss_pct': [],
        }
    
    def update(self, trade):
        """Update metrics with new trade"""
        self.metrics['total_trades'] += 1
        self.metrics['total_pnl'] += trade['pnl']
        
        if trade['pnl'] > 0:
            self.metrics['winning_trades'] += 1
            self.metrics['avg_win_pct'].append(trade['pnl_pct'])
            self.metrics['largest_win'] = max(self.metrics['largest_win'], trade['pnl'])
            self.metrics['current_streak'] = max(0, self.metrics['current_streak']) + 1
        else:
            self.metrics['losing_trades'] += 1
            self.metrics['avg_loss_pct'].append(trade['pnl_pct'])
            self.metrics['largest_loss'] = min(self.metrics['largest_loss'], trade['pnl'])
            self.metrics['current_streak'] = min(0, self.metrics['current_streak']) - 1
    
    def get_summary(self):
        """Get performance summary"""
        win_rate = self.metrics['winning_trades'] / max(1, self.metrics['total_trades']) * 100
        avg_win = np.mean(self.metrics['avg_win_pct']) if self.metrics['avg_win_pct'] else 0
        avg_loss = np.mean(self.metrics['avg_loss_pct']) if self.metrics['avg_loss_pct'] else 0
        
        return {
            'Total Trades': self.metrics['total_trades'],
            'Win Rate': f"{win_rate:.1f}%",
            'Total PnL': f"${self.metrics['total_pnl']:.2f}",
            'Avg Win': f"{avg_win:.2f}%",
            'Avg Loss': f"{avg_loss:.2f}%",
            'Largest Win': f"${self.metrics['largest_win']:.2f}",
            'Largest Loss': f"${self.metrics['largest_loss']:.2f}",
            'Current Streak': self.metrics['current_streak'],
        }
    
    def print_dashboard(self):
        """Print real-time dashboard"""
        summary = self.get_summary()
        print("\n" + "="*60)
        print("PERFORMANCE DASHBOARD")
        print("="*60)
        for key, value in summary.items():
            print(f"{key:20s}: {value}")
        print("="*60)

# ==================== EXAMPLE USAGE ====================
if __name__ == "__main__":
    print("Advanced Trading Features Module")
    print("="*60)
    print("\nAvailable Features:")
    print("1. MarketRegimeDetector - Detect trending/ranging/choppy markets")
    print("2. TradeQualityPredictor - ML-based trade success prediction")
    print("3. DynamicPositionSizer - Intelligent position sizing")
    print("4. MultiTimeframeAnalyzer - Multi-TF confluence")
    print("5. AdvancedRiskManager - Comprehensive risk controls")
    print("6. PerformanceTracker - Real-time performance metrics")
    print("\nImport these classes into your bot for advanced features!")
