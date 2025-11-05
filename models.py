import os
import logging
from datetime import datetime
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import String, Integer, Float, Text, DateTime, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)


def init_db(app: Flask):
    """Initialize the database with the Flask app"""
    logger = logging.getLogger(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///crypto_signals.db")
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
    }
    db.init_app(app)
    
    with app.app_context():
        try:
            db.create_all()
        except Exception as e:
            logger.warning(f"Database initialization issue (may be normal): {e}")


class Signal(Base):
    __tablename__ = 'signals'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    exchange: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    signal_type: Mapped[str] = mapped_column(String(10), nullable=False, index=True)  # LONG, SHORT, NEUTRAL
    strategy_name: Mapped[str] = mapped_column(String(50), nullable=True, index=True)
    
    # Price data
    price: Mapped[float] = mapped_column(Float, nullable=False)
    entry_price: Mapped[float] = mapped_column(Float, nullable=True)
    stop_loss: Mapped[float] = mapped_column(Float, nullable=True)
    take_profit: Mapped[float] = mapped_column(Float, nullable=True)
    
    # Technical indicators
    rsi: Mapped[float] = mapped_column(Float, nullable=True)
    ema9: Mapped[float] = mapped_column(Float, nullable=True)
    ema55: Mapped[float] = mapped_column(Float, nullable=True)
    ema200: Mapped[float] = mapped_column(Float, nullable=True)
    macd: Mapped[float] = mapped_column(Float, nullable=True)
    macd_signal: Mapped[float] = mapped_column(Float, nullable=True)
    bb_upper: Mapped[float] = mapped_column(Float, nullable=True)
    bb_lower: Mapped[float] = mapped_column(Float, nullable=True)
    atr: Mapped[float] = mapped_column(Float, nullable=True)
    
    # Volume and market data
    volume_change: Mapped[float] = mapped_column(Float, nullable=True)
    market_cap: Mapped[float] = mapped_column(Float, nullable=True)
    
    # Signal strength and metadata
    strength: Mapped[float] = mapped_column(Float, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=True)
    reasons: Mapped[str] = mapped_column(Text, nullable=True)
    bos_detected: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Multiple timeframe confirmation
    timeframe_1h: Mapped[str] = mapped_column(String(10), nullable=True)
    timeframe_4h: Mapped[str] = mapped_column(String(10), nullable=True)
    timeframe_1d: Mapped[str] = mapped_column(String(10), nullable=True)
    
    # On-chain data
    onchain_available: Mapped[bool] = mapped_column(Boolean, default=False)
    holder_count: Mapped[int] = mapped_column(Integer, nullable=True)
    whale_activity: Mapped[str] = mapped_column(String(20), nullable=True)
    transaction_volume: Mapped[float] = mapped_column(Float, nullable=True)
    
    # Performance tracking
    is_closed: Mapped[bool] = mapped_column(Boolean, default=False)
    exit_price: Mapped[float] = mapped_column(Float, nullable=True)
    profit_loss: Mapped[float] = mapped_column(Float, nullable=True)
    profit_loss_percent: Mapped[float] = mapped_column(Float, nullable=True)
    win: Mapped[bool] = mapped_column(Boolean, nullable=True)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    closed_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)


class ScanHistory(Base):
    __tablename__ = 'scan_history'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    binance_scanned: Mapped[int] = mapped_column(Integer, nullable=False)
    mexc_scanned: Mapped[int] = mapped_column(Integer, nullable=False)
    signals_found: Mapped[int] = mapped_column(Integer, nullable=False)
    scan_duration: Mapped[float] = mapped_column(Float, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class CustomStrategy(Base):
    __tablename__ = 'custom_strategies'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Strategy configuration stored as JSON
    # Example: {"indicators": ["ema9", "ema200", "rsi"], "conditions": [...]}
    config: Mapped[dict] = mapped_column(JSON, nullable=False)
    
    # Performance metrics
    total_signals: Mapped[int] = mapped_column(Integer, default=0)
    winning_signals: Mapped[int] = mapped_column(Integer, default=0)
    losing_signals: Mapped[int] = mapped_column(Integer, default=0)
    win_rate: Mapped[float] = mapped_column(Float, default=0.0)
    avg_profit: Mapped[float] = mapped_column(Float, default=0.0)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SignalPerformance(Base):
    __tablename__ = 'signal_performance'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    signal_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    symbol: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    strategy_name: Mapped[str] = mapped_column(String(50), nullable=True, index=True)
    
    entry_price: Mapped[float] = mapped_column(Float, nullable=False)
    current_price: Mapped[float] = mapped_column(Float, nullable=True)
    highest_price: Mapped[float] = mapped_column(Float, nullable=True)
    lowest_price: Mapped[float] = mapped_column(Float, nullable=True)
    
    unrealized_pnl: Mapped[float] = mapped_column(Float, nullable=True)
    unrealized_pnl_percent: Mapped[float] = mapped_column(Float, nullable=True)
    
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
