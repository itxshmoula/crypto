# Crypto Signal Review Dashboard

## Prerequisites

- Node.js (v16 or later)
- npm (Node Package Manager)

## Installation

1. Install Node.js from [https://nodejs.org/](https://nodejs.org/)

2. Clone this repository:
```bash
git clone <repository-url>
cd crypto-signal-review
```

3. Install dependencies:
```bash
npm install
```

4. Start the development server:
```bash
npm run dev
```

5. Open [http://localhost:3000](http://localhost:3000) in your browser

## Features

- Real-time crypto trading signals
- Technical indicators (EMA, RSI, MACD, Bollinger Bands)
- On-chain data analysis
- Signal strength scoring system
- Card and table views
- Light/dark mode
- Auto-refresh every 3 minutes

## Signal Scoring System

- Technical Confirmation (3 points)
- Volume Confirmation (2 points)
- On-Chain Bias (3 points)
- Multi-Timeframe Alignment (2 points)

Total Score Interpretation:
- ≥7: Strong signal
- 5-6.9: Moderate signal
- <5: Weak signal (filtered out by default)

## Development

This project uses:
- React for UI components
- Tailwind CSS for styling
- Vite as build tool
- date-fns for date formatting
- Heroicons for icons