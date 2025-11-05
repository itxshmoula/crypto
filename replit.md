# Crypto Analysis Dashboard

## Overview

This is an advanced real-time cryptocurrency analysis dashboard that scans trading pairs from Binance and MEXC exchanges with powerful features including:
- **Advanced Technical Analysis**: MACD, Bollinger Bands, ATR, Volume Profile, EMA/RSI
- **Break of Structure (BOS) Detection**: Identifies key market structure breaks
- **Multi-Timeframe Confirmation**: Analyzes 1h, 4h, 1d timeframes for signal validation
- **Custom Strategy Engine**: User's EMA 9/200 + BOS strategy + ability to create custom strategies
- **Signal Performance Tracking**: Win/loss ratio, profit tracking, strategy analytics
- **Risk Management**: Auto-calculated stop-loss and take-profit based on ATR
- **Real-Time Notifications**: Browser notifications for high-strength signals
- **PostgreSQL Database**: Production-ready data persistence and analytics

## User Preferences

Preferred communication style: Simple, everyday language.
Trading Strategy: EMA 9/200 crossover + BOS + Momentum confirmation

## Recent Changes

**October 18, 2025 - COMPLETE IMPLEMENTATION DEPLOYED**
- **✅ All Backend Modules Created**: 
  - exchange_scanner.py: Fetches top 80 coins by volume from Binance and MEXC
  - technical_analysis.py: Calculates EMA 9/55/200, RSI 21, MACD 24/52/18, Bollinger Bands, ATR
  - signal_detector.py: Combines signals and prevents duplicates
  - bos_detector.py: Detects Break of Structure with swing high/low analysis
  - multi_timeframe.py: Analyzes 1h, 4h, 1d timeframes for trend confirmation
  - strategy_engine.py: EMA/BOS/Momentum strategy with dynamic stop-loss/take-profit
  - notifications.py: Browser notifications for high-strength signals (>= 7)
  - db_storage.py: PostgreSQL operations with SQLAlchemy 2.0
  - onchain_analysis.py: Placeholder for future blockchain data integration
  
- **✅ Complete Frontend Dashboard**:
  - Beautiful gradient header with "Crypto Signal Dashboard" branding
  - Real-time statistics bar: Total Signals, Last 24h, Win Rate, Scan Status
  - Advanced filters: Exchange, Signal Type, Min Strength, BOS Only
  - Signal cards with: Price, RSI, Stop-Loss, Take-Profit, EMA values, MACD, Reasons
  - Multi-timeframe badges (1h, 4h, 1d) showing trend confirmation
  - Auto-refresh every 30 seconds
  - Manual scan trigger button
  - Responsive design with Tailwind CSS
  - Empty state message when no signals found
  
- **✅ Database Integration**:
  - Fixed SQLAlchemy 2.0 syntax (replaced Model.query with db.session.query)
  - All database operations working correctly
  - Proper error handling and rollback on failures
  
- **✅ Production Ready**:
  - Gunicorn server running on port 5000 with 2 workers
  - All API endpoints tested and working
  - No critical errors in logs
  - Dashboard fully functional and responsive

**October 18, 2025 - MAJOR ACCURACY & INTELLIGENCE UPGRADE**
- **✅ Optimized Technical Indicators**: 
  - Added EMA 55 for mid-term trend context (now using EMA 9/55/200)
  - Updated RSI to 21-period for smoother momentum signals
  - Tuned MACD to 24/52/18 to reduce false crossovers in crypto markets
  - Enhanced multi-layer EMA alignment detection (strong bullish/bearish when 9>55>200)
  
- **✅ Liquidity-Based Coin Filtering**:
  - Now scans only top 80 coins by 24h volume from each exchange
  - Filters out coins with < $100k daily volume (low liquidity)
  - Ranks coins by USDT quote volume for better tradability
  - Reduces noise from low-quality, illiquid pairs
  
- **✅ Volatility-Adjusted Risk Management**:
  - Dynamic stop-loss/take-profit based on timeframe and ATR%
  - Intraday (5m/15m): 1x SL, 2x TP (tighter stops for fast trades)
  - Short-term (1h/4h): 1.5x SL, 2.5x TP (balanced approach)
  - Long-term (1d+): 2x SL, 4x TP (wider stops for swing trades)
  - Adjusts multipliers based on volatility (tighter stops in high volatility)
  
- **✅ Improved Scan Settings**:
  - Changed base timeframe from 15m to 5m for faster signal detection
  - Optimized scan interval from 3min to 5min for better API stability
  - Reduced API calls while increasing signal quality
  
- **✅ Database Schema Enhancement**:
  - Added ema55 field to signals table
  - Updated all storage and analysis pipelines for EMA 55
  
**October 18, 2025 - Initial Advanced Features**
- Migrated from JSON storage to PostgreSQL database
- Added advanced technical indicators: MACD, Bollinger Bands, Volume Profile, ATR
- Implemented Break of Structure (BOS) detection
- Created multi-timeframe analysis (1h, 4h, 1d)
- Built custom strategy engine with EMA 9/200 + BOS + Momentum strategy
- Added custom strategy builder for user-defined strategies
- Signal performance tracking with win/loss ratios
- Browser notification system for strong signals (strength >= 7)
- Production deployment with gunicorn

**October 15, 2025 - Signal Detection Fix**
- Fixed critical bug where SHORT signals weren't being detected
- Preserved signed strength values (-5 for SHORT, +5 for LONG)
- Verified: Dashboard correctly detects both LONG and SHORT signals

## System Architecture

### Frontend Architecture

**Technology Stack**: Flask templating with Tailwind CSS
- Single-page dashboard design using server-side rendering
- Real-time updates through AJAX polling to backend endpoints
- Responsive grid layout displaying signal cards and statistics
- Color-coded signal visualization (green for long, red for short, gray for neutral)

**Design Pattern**: Traditional server-rendered HTML with progressive enhancement
- Minimal JavaScript for dynamic updates
- Tailwind utility classes for styling without custom CSS
- Tab-based navigation for filtering signals by exchange or type

### Backend Architecture

**Core Framework**: Flask web application
- Asynchronous cryptocurrency data fetching using aiohttp
- Background job scheduling via APScheduler for automated scanning
- Modular service-oriented architecture with separation of concerns

**Key Components**:

1. **ExchangeScanner** (`backend/exchange_scanner.py`)
   - Handles API communication with Binance and MEXC exchanges
   - Fetches trading pairs, klines (candlestick data), and 24h ticker information
   - Implements exchange-specific URL endpoints and data formatting
   - Uses async/await pattern for concurrent API requests

2. **TechnicalAnalysis** (`backend/technical_analysis.py`)
   - Processes candlestick data using pandas DataFrames
   - Calculates technical indicators: EMA9, EMA200, RSI14
   - Implements signal logic based on crossovers and indicator zones
   - Handles different data formats from multiple exchanges (Binance 12-column vs MEXC 8-column)
   - Signal strength scoring system based on multiple technical factors

3. **OnChainAnalysis** (`backend/onchain_analysis.py`)
   - Placeholder architecture for blockchain data integration
   - Supports multiple chains: Ethereum, BSC, Polygon
   - Designed to fetch holder counts, whale activity, and transaction metrics
   - API endpoints configured for Etherscan, BscScan, and PolygonScan

4. **SignalDetector** (`backend/signal_detector.py`)
   - Combines technical and on-chain analysis results
   - Implements signal strength calculation and classification
   - Categorizes signals as LONG, SHORT, or NEUTRAL
   - Deduplication logic to prevent duplicate signals

5. **LocalStorage** (`backend/storage.py`)
   - JSON file-based persistence for signals and scan history
   - Maintains historical records of all generated signals
   - Tracks scan statistics (coins scanned per exchange, signals found)
   - Simple CRUD operations for signal and history management

**Scheduling Pattern**: Background job executor
- APScheduler runs periodic scans independently of web requests
- Scan progress flag prevents concurrent scans
- Async task execution for analyzing multiple coins in parallel

### Data Storage

**Storage Solution**: PostgreSQL Database (Neon-backed)
- Production-ready relational database with ACID compliance
- Four primary tables: `signals`, `scan_history`, `custom_strategies`, `signal_performance`
- Indexed columns for fast querying on exchange, signal_type, strategy_name, timestamps
- SQLAlchemy 2.0 ORM with Flask-SQLAlchemy integration

**Data Model**:
- **signals**: Stores all detected trading signals with full technical indicator data, BOS status, multi-timeframe confirmation, stop-loss/take-profit levels, and performance metrics
- **scan_history**: Tracks all scanning operations with coins scanned, signals found, and scan duration
- **custom_strategies**: Stores user-defined trading strategies with configuration JSON, performance stats, and win rates
- **signal_performance**: Tracks real-time performance of open signals with unrealized P/L

**Database Features**:
- Automatic timestamp tracking with `created_at` and `updated_at`
- Signal performance tracking with `is_closed`, `exit_price`, `profit_loss_percent`, and `win` fields
- Strategy analytics with `win_rate`, `avg_profit`, and signal counts
- Connection pooling with `pool_recycle=300` and `pool_pre_ping=True` for reliability

**Migration**: Migrated from JSON files to PostgreSQL for:
- Better query performance and filtering capabilities
- ACID transactions for data integrity
- Scalability to millions of signals
- Advanced analytics and reporting
- Production-ready reliability

### External Dependencies

**Exchange APIs**:
- **Binance US API** (`api.binance.us`): Trading pairs, klines, 24h ticker data
- **MEXC API** (`api.mexc.com`): Trading pairs, klines, 24h ticker data
- Both APIs accessed without authentication for public market data
- Rate limiting handled through async request management

**Blockchain Explorers** (configured but not actively used):
- **Etherscan API**: Ethereum on-chain data
- **BscScan API**: Binance Smart Chain data  
- **PolygonScan API**: Polygon network data
- Intended for holder analysis, whale tracking, and transaction monitoring

**Python Libraries**:
- **Flask**: Web framework for HTTP routing and templating
- **aiohttp**: Async HTTP client for exchange API requests
- **pandas**: Data manipulation and technical indicator calculations
- **ta (Technical Analysis Library)**: Pre-built EMA and RSI indicators
- **APScheduler**: Background job scheduling for automated scans
- **numpy**: Numerical operations supporting technical analysis

**Frontend Dependencies**:
- **Tailwind CSS** (CDN): Utility-first styling framework
- No build process required, loaded directly from CDN

**Architecture Decision**: Async-first approach
- Problem: Need to scan hundreds of coins across multiple exchanges efficiently
- Solution: Asyncio with aiohttp for concurrent API requests
- Alternative: Synchronous requests would be too slow
- Trade-off: Increased complexity but 10-100x performance improvement