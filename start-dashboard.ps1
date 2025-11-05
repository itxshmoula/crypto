# Simple PowerShell web server to serve the Crypto Signal Dashboard
# This script serves static files and provides mock API endpoints

# Import required modules
Import-Module WebAdministration -ErrorAction SilentlyContinue

# Define the port
$port = 8000
$rootPath = Get-Location

Write-Host "Starting Crypto Signal Dashboard..."
Write-Host "Dashboard will be available at http://localhost:$port"
Write-Host "Press Ctrl+C to stop the server"
Write-Host ""

# Create a simple HTTP listener
$http = [System.Net.HttpListener]::new()
$http.Prefixes.Add("http://localhost:$port/")
$http.Start()

# Mock data
$mockSignals = @(
    @{
        id = 1
        symbol = "BTCUSDT"
        exchange = "mexc"
        signal_type = "LONG"
        strategy_name = "ema_bos_momentum"
        price = 43250.50
        entry_price = 43250.50
        stop_loss = 42100.00
        take_profit = 45500.00
        rsi = 45.3
        ema9 = 42900.25
        ema55 = 41800.75
        ema200 = 40100.50
        macd = 125.5
        macd_signal = 85.2
        bb_upper = 44100.75
        bb_lower = 41900.25
        atr = 850.25
        volume_change = 15.7
        strength = 8.2
        confidence = 0.85
        reasons = "Bullish EMA alignment (9>55>200); RSI in bullish zone; MACD bullish crossover; High volume (+15.7%)"
        bos_detected = $true
        timeframe_1h = "BULLISH"
        timeframe_4h = "BULLISH"
        timeframe_1d = "BULLISH"
        onchain_available = $false
        is_closed = $false
        created_at = (Get-Date).AddMinutes(-5).ToString("o")
    },
    @{
        id = 2
        symbol = "ETHUSDT"
        exchange = "mexc"
        signal_type = "LONG"
        strategy_name = "ema_bos_momentum"
        price = 2580.75
        entry_price = 2580.75
        stop_loss = 2495.50
        take_profit = 2720.25
        rsi = 52.1
        ema9 = 2550.25
        ema55 = 2480.50
        ema200 = 2390.75
        macd = 45.2
        macd_signal = 32.7
        bb_upper = 2650.50
        bb_lower = 2490.25
        atr = 65.75
        volume_change = 22.3
        strength = 7.5
        confidence = 0.78
        reasons = "Price above key EMAs; MACD bullish crossover; High volume (+22.3%)"
        bos_detected = $false
        timeframe_1h = "BULLISH"
        timeframe_4h = "NEUTRAL"
        timeframe_1d = "BULLISH"
        onchain_available = $false
        is_closed = $false
        created_at = (Get-Date).AddMinutes(-12).ToString("o")
    },
    @{
        id = 3
        symbol = "SOLUSDT"
        exchange = "mexc"
        signal_type = "SHORT"
        strategy_name = "ema_bos_momentum"
        price = 98.45
        entry_price = 98.45
        stop_loss = 102.50
        take_profit = 92.75
        rsi = 72.3
        ema9 = 99.25
        ema55 = 101.50
        ema200 = 105.75
        macd = -18.5
        macd_signal = -12.3
        bb_upper = 103.25
        bb_lower = 91.75
        atr = 3.85
        volume_change = 35.7
        strength = -6.8
        confidence = 0.72
        reasons = "Bearish EMA alignment (9<55<200); RSI overbought (72.3); MACD bearish crossover"
        bos_detected = $true
        timeframe_1h = "BEARISH"
        timeframe_4h = "BEARISH"
        timeframe_1d = "NEUTRAL"
        onchain_available = $false
        is_closed = $false
        created_at = (Get-Date).AddMinutes(-18).ToString("o")
    }
)

# Handle requests
while ($http.IsListening) {
    $context = $http.GetContext()
    $request = $context.Request
    $response = $context.Response
    
    $url = $request.Url.AbsolutePath
    Write-Host "$(Get-Date -Format 'HH:mm:ss') - $($request.HttpMethod) $url"
    
    try {
        # Handle API endpoints
        if ($url -eq "/api/signals" -or $url -eq "/api/signals/filtered") {
            $response.ContentType = "application/json"
            $data = @{
                signals = $mockSignals
                total = $mockSignals.Length
            }
            $json = $data | ConvertTo-Json -Depth 10
            $buffer = [System.Text.Encoding]::UTF8.GetBytes($json)
        }
        elseif ($url -eq "/api/stats") {
            $response.ContentType = "application/json"
            $stats = @{
                stats = @{
                    total_signals = $mockSignals.Length
                    open_signals = $mockSignals.Length
                    closed_signals = 0
                    winning_signals = 2
                    losing_signals = 1
                    win_rate = 66.67
                    signals_24h = $mockSignals.Length
                }
                last_scan = @{
                    binance_scanned = 0
                    mexc_scanned = 200
                    signals_found = $mockSignals.Length
                    timestamp = (Get-Date).ToString("o")
                }
                scan_in_progress = $false
            }
            $json = $stats | ConvertTo-Json -Depth 10
            $buffer = [System.Text.Encoding]::UTF8.GetBytes($json)
        }
        else {
            # Serve static files
            $filePath = $url.TrimStart("/")
            if ([string]::IsNullOrEmpty($filePath)) {
                $filePath = "templates/index.html"
            }
            
            $fullPath = Join-Path $rootPath $filePath
            
            # If it's a directory, try to serve index.html
            if (Test-Path $fullPath -PathType Container) {
                $fullPath = Join-Path $fullPath "index.html"
            }
            
            # If file doesn't exist, serve index.html
            if (-not (Test-Path $fullPath -PathType Leaf)) {
                $fullPath = Join-Path $rootPath "templates/index.html"
            }
            
            # Determine content type
            if ($fullPath.EndsWith(".html")) {
                $response.ContentType = "text/html"
            }
            elseif ($fullPath.EndsWith(".css")) {
                $response.ContentType = "text/css"
            }
            elseif ($fullPath.EndsWith(".js")) {
                $response.ContentType = "application/javascript"
            }
            else {
                $response.ContentType = "application/octet-stream"
            }
            
            $buffer = [System.IO.File]::ReadAllBytes($fullPath)
        }
        
        $response.ContentLength64 = $buffer.Length
        $response.OutputStream.Write($buffer, 0, $buffer.Length)
    }
    catch {
        Write-Host "Error: $_"
        $response.StatusCode = 500
    }
    finally {
        $response.Close()
    }
}

$http.Stop()