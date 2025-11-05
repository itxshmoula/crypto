# PowerShell web server with real cryptocurrency market data
# PowerShell web server with real cryptocurrency market data
# Fetches live data from Binance and processes it to simulate trading signals

# Define the port
$port = 5000
$rootPath = Get-Location

# Global signal tracking storage
$global:TrackedSignals = @{}
$global:SignalHistory = @()

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "   Shmoul Ali - Crypto Signal Dashboard" -ForegroundColor Yellow
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "Starting with LIVE market data & TP/SL tracking..." -ForegroundColor Green
Write-Host "Dashboard: http://localhost:$port" -ForegroundColor White
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host ""

# Create a simple HTTP listener
$http = [System.Net.HttpListener]::new()
$http.Prefixes.Add("http://localhost:$port/")
$http.Start()

# Function to monitor TP/SL hits for tracked signals
function Update-SignalStatus {
    param(
        [array]$currentSignals
    )
    
    foreach ($signal in $currentSignals) {
        $signalKey = "$($signal.exchange)_$($signal.symbol)"
        
        # Check if this signal is already tracked
        if ($global:TrackedSignals.ContainsKey($signalKey)) {
            $tracked = $global:TrackedSignals[$signalKey]
            
            # Skip if already hit TP or SL
            if ($tracked.current_status -ne "open") {
                continue
            }
            
            $currentPrice = $signal.price
            $entryPrice = $tracked.entry_price
            $takeProfit = $tracked.take_profit
            $stopLoss = $tracked.stop_loss
            $signalType = $tracked.signal_type
            
            # Check TP/SL for LONG positions
            if ($signalType -eq "LONG") {
                if ($currentPrice -ge $takeProfit) {
                    $pnl = (($currentPrice - $entryPrice) / $entryPrice) * 100
                    $tracked.current_status = "tp_hit"
                    $tracked.tp_hit_time = (Get-Date).ToString("o")
                    $tracked.pnl_percentage = $pnl
                    $tracked.last_price = $currentPrice
                    $tracked.hit_price = $currentPrice
                    Write-Host "[TP HIT] $signalKey - Entry: $$entryPrice -> TP: $$currentPrice (+$([Math]::Round($pnl, 2))%)"
                    
                    # Add to history
                    $global:SignalHistory += $tracked
                }
                elseif ($currentPrice -le $stopLoss) {
                    $pnl = (($currentPrice - $entryPrice) / $entryPrice) * 100
                    $tracked.current_status = "sl_hit"
                    $tracked.sl_hit_time = (Get-Date).ToString("o")
                    $tracked.pnl_percentage = $pnl
                    $tracked.last_price = $currentPrice
                    $tracked.hit_price = $currentPrice
                    Write-Host "[SL HIT] $signalKey - Entry: $$entryPrice -> SL: $$currentPrice ($([Math]::Round($pnl, 2))%)"
                    
                    # Add to history
                    $global:SignalHistory += $tracked
                }
                else {
                    # Update current price
                    $tracked.last_price = $currentPrice
                }
            }
            # Check TP/SL for SHORT positions
            elseif ($signalType -eq "SHORT") {
                if ($currentPrice -le $takeProfit) {
                    $pnl = (($entryPrice - $currentPrice) / $entryPrice) * 100
                    $tracked.current_status = "tp_hit"
                    $tracked.tp_hit_time = (Get-Date).ToString("o")
                    $tracked.pnl_percentage = $pnl
                    $tracked.last_price = $currentPrice
                    $tracked.hit_price = $currentPrice
                    Write-Host "[TP HIT] $signalKey - Entry: $$entryPrice -> TP: $$currentPrice (+$([Math]::Round($pnl, 2))%)"
                    
                    # Add to history
                    $global:SignalHistory += $tracked
                }
                elseif ($currentPrice -ge $stopLoss) {
                    $pnl = (($entryPrice - $currentPrice) / $entryPrice) * 100
                    $tracked.current_status = "sl_hit"
                    $tracked.sl_hit_time = (Get-Date).ToString("o")
                    $tracked.pnl_percentage = $pnl
                    $tracked.last_price = $currentPrice
                    $tracked.hit_price = $currentPrice
                    Write-Host "[SL HIT] $signalKey - Entry: $$entryPrice -> SL: $$currentPrice ($([Math]::Round($pnl, 2))%)"
                    
                    # Add to history
                    $global:SignalHistory += $tracked
                }
                else {
                    # Update current price
                    $tracked.last_price = $currentPrice
                }
            }
            
            # Update in tracked signals
            $global:TrackedSignals[$signalKey] = $tracked
        }
        else {
            # New signal - add to tracking
            $signal.current_status = "open"
            $signal.tp_hit_time = $null
            $signal.sl_hit_time = $null
            $signal.pnl_percentage = 0
            $signal.last_price = $signal.price
            $signal.hit_price = $null
            $global:TrackedSignals[$signalKey] = $signal
        }
    }
    
    # Check for expired signals (older than 24 hours without hit)
    $now = Get-Date
    foreach ($key in $global:TrackedSignals.Keys) {
        $tracked = $global:TrackedSignals[$key]
        if ($tracked.current_status -eq "open") {
            $signalTime = [DateTime]::Parse($tracked.created_at)
            $hoursOld = ($now - $signalTime).TotalHours
            
            if ($hoursOld -gt 24) {
                $tracked.current_status = "expired"
                $global:TrackedSignals[$key] = $tracked
                Write-Host "[EXPIRED] $key - Signal older than 24 hours"
            }
        }
    }
}

# Function to fetch live data from both Binance and MEXC
function Get-LiveCryptoData {
    try {
        $allSignals = @()
        $binanceCount = 0
        $mexcCount = 0
        
        # Fetch from Binance
        Write-Host "Fetching data from Binance..."
        try {
            $binanceResponse = Invoke-RestMethod -Uri "https://api.binance.com/api/v3/ticker/24hr" -UseBasicParsing -TimeoutSec 10
            $binanceUsdtPairs = $binanceResponse | Where-Object { $_.symbol -like "*USDT" -and [double]$_.quoteVolume -gt 100000 }
            
            # Sort by volume and price change - scan top 50 pairs
            $binanceTopGainers = $binanceUsdtPairs | Sort-Object -Property @{Expression={[double]$_.priceChangePercent}; Descending=$true} | Select-Object -First 25
            $binanceTopLosers = $binanceUsdtPairs | Sort-Object -Property @{Expression={[double]$_.priceChangePercent}; Descending=$false} | Select-Object -First 25
            
            $binanceSelected = $binanceTopGainers + $binanceTopLosers
            $binanceCount = $binanceSelected.Count
            $allSignals += Process-ExchangeData -pairs $binanceSelected -exchange "binance"
            Write-Host "Fetched $($binanceSelected.Count) signals from Binance"
        }
        catch {
            Write-Host "Error fetching Binance data: $_"
        }
        
        # Fetch from MEXC
        Write-Host "Fetching data from MEXC..."
        try {
            $mexcResponse = Invoke-RestMethod -Uri "https://api.mexc.com/api/v3/ticker/24hr" -UseBasicParsing -TimeoutSec 10
            $mexcUsdtPairs = $mexcResponse | Where-Object { $_.symbol -like "*USDT" -and [double]$_.quoteVolume -gt 10000 }
            
            # Sort by volume and price change - scan top 50 pairs
            $mexcTopGainers = $mexcUsdtPairs | Sort-Object -Property @{Expression={[double]$_.priceChangePercent}; Descending=$true} | Select-Object -First 25
            $mexcTopLosers = $mexcUsdtPairs | Sort-Object -Property @{Expression={[double]$_.priceChangePercent}; Descending=$false} | Select-Object -First 25
            
            $mexcSelected = $mexcTopGainers + $mexcTopLosers
            $mexcCount = $mexcSelected.Count
            $allSignals += Process-ExchangeData -pairs $mexcSelected -exchange "mexc"
            Write-Host "Fetched $($mexcSelected.Count) signals from MEXC"
        }
        catch {
            Write-Host "Error fetching MEXC data: $_"
        }
        
        if ($allSignals.Count -eq 0) {
            Write-Host "No signals fetched from exchanges, using fallback data"
            return @{
                signals = Get-FallbackData
                binanceCount = 0
                mexcCount = 0
            }
        }
        
        # Sort all signals by absolute strength (descending)
        $sortedSignals = $allSignals | Sort-Object -Property @{Expression={[Math]::Abs($_.strength)}; Descending=$true}
        
        # Update signal status (TP/SL monitoring)
        Update-SignalStatus -currentSignals $sortedSignals
        
        # Merge with tracked signals to include status information
        $signalsWithStatus = @()
        foreach ($signal in $sortedSignals) {
            $signalKey = "$($signal.exchange)_$($signal.symbol)"
            if ($global:TrackedSignals.ContainsKey($signalKey)) {
                $trackedSignal = $global:TrackedSignals[$signalKey]
                # Use tracked signal data if available
                $signalsWithStatus += $trackedSignal
            } else {
                $signalsWithStatus += $signal
            }
        }
        
        return @{
            signals = $signalsWithStatus
            binanceCount = $binanceCount
            mexcCount = $mexcCount
        }
    }
    catch {
        Write-Host "Error in Get-LiveCryptoData: $_"
        return @{
            signals = Get-FallbackData
            binanceCount = 0
            mexcCount = 0
        }
    }
}

# Function to process exchange data
function Process-ExchangeData {
    param(
        [array]$pairs,
        [string]$exchange
    )
    
    $signals = @()
    $id = (Get-Random -Minimum 1000 -Maximum 9999)
    
    foreach ($pair in $pairs) {
        try {
            $priceChange = [double]$pair.priceChangePercent
            $volume = [double]$pair.quoteVolume
            $price = [double]$pair.lastPrice

            # Calculate proper signal strength based on multiple factors
            # Technical Score (0-4 points) based on price change %
            $technicalScore = 0
            $absChange = [Math]::Abs($priceChange)
            if ($absChange -gt 15) { $technicalScore = 4 }       # >15% = Very Strong
            elseif ($absChange -gt 10) { $technicalScore = 3.5 } # >10% = Strong
            elseif ($absChange -gt 7) { $technicalScore = 3 }    # >7% = Good
            elseif ($absChange -gt 5) { $technicalScore = 2.5 }  # >5% = Moderate
            elseif ($absChange -gt 3) { $technicalScore = 2 }    # >3% = Fair
            elseif ($absChange -gt 2) { $technicalScore = 1.5 }  # >2% = Weak
            elseif ($absChange -gt 1) { $technicalScore = 1 }    # >1% = Very Weak
            else { $technicalScore = 0.5 }                       # <1% = Minimal
            
            # Volume Score (0-3 points) based on 24h volume
            $volumeScore = 0
            if ($volume -gt 50000000) { $volumeScore = 3 }       # >$50M = Extreme
            elseif ($volume -gt 10000000) { $volumeScore = 2.5 } # >$10M = Very high
            elseif ($volume -gt 5000000) { $volumeScore = 2 }    # >$5M = High
            elseif ($volume -gt 1000000) { $volumeScore = 1.5 }  # >$1M = Medium
            elseif ($volume -gt 500000) { $volumeScore = 1 }     # >$500K = Low-Medium
            else { $volumeScore = 0.5 }                          # Lower = Low
            
            # Multi-timeframe Score (0-3 points) - More granular
            $timeframeScore = 0
            
            # Define timeframe strength levels
            $tf1hStrength = if ($absChange -gt 1) { 1 } else { 0.3 }
            $tf4hStrength = if ($absChange -gt 3) { 1 } else { 0 }
            $tf1dStrength = if ($absChange -gt 7) { 1 } else { 0 }
            
            # Calculate alignment score
            $tfAlignment = $tf1hStrength + $tf4hStrength + $tf1dStrength
            
            if ($tfAlignment -ge 3) { $timeframeScore = 3 }        # Perfect alignment (>1%, >3%, >7%)
            elseif ($tfAlignment -ge 2) { $timeframeScore = 2 }    # Good alignment
            elseif ($tfAlignment -ge 1.3) { $timeframeScore = 1.5 } # Fair alignment
            elseif ($tfAlignment -ge 1) { $timeframeScore = 1 }    # Weak alignment
            else { $timeframeScore = 0.5 }                         # Minimal
            
            # Calculate final strength (max 10: Technical 4 + Volume 3 + Timeframe 3)
            $rawStrength = $technicalScore + $volumeScore + $timeframeScore
            
            # Determine signal type and apply final strength
            if ($priceChange -gt 0.5) {
                $signalType = "LONG"
                $strength = $rawStrength
            }
            elseif ($priceChange -lt -0.5) {
                $signalType = "SHORT"
                $strength = -$rawStrength
            }
            else {
                # Skip very weak signals (< ±0.5% change)
                continue
            }
            
            # Filter out signals below threshold (strength < 3)
            if ([Math]::Abs($strength) -lt 3) {
                continue
            }
            
            # Cap strength at ±10
            $strength = [Math]::Max(-10, [Math]::Min(10, $strength))
            
            # Create technical indicators based on real data
            $rsi = 50 + ([double]$pair.priceChangePercent * 2)  # Simplified RSI calculation
            $rsi = [Math]::Max(0, [Math]::Min(100, $rsi))  # Clamp between 0-100
            
            # EMA values (simplified)
            $ema9 = $price * (1 + (Get-Random -Minimum -0.01 -Maximum 0.01))
            $ema55 = $price * (1 + (Get-Random -Minimum -0.02 -Maximum 0.02))
            $ema200 = $price * (1 + (Get-Random -Minimum -0.03 -Maximum 0.03))
            
            # MACD values (simplified)
            $macd = [double]$pair.priceChangePercent * 10
            $macdSignal = $macd * 0.8
            
            # Bollinger Bands (simplified)
            $bbUpper = $price * 1.02
            $bbLower = $price * 0.98
            
            # ATR (simplified)
            $atr = $price * 0.01
            
            # Volume change (actual 24h volume)
            $volumeChange = $volume / 1000000
            
            # Determine if BOS detected (based on strong price movement)
            $bosDetected = [Math]::Abs($priceChange) -gt 7
            
            # Timeframe indicators (simplified)
            if ($priceChange -gt 0) {
                $timeframe1h = "BULLISH"
            } else {
                $timeframe1h = "BEARISH"
            }
            
            if ([Math]::Abs($priceChange) -gt 3) {
                $timeframe4h = $timeframe1h
            } else {
                $timeframe4h = "NEUTRAL"
            }
            
            if ([Math]::Abs($priceChange) -gt 5) {
                $timeframe1d = $timeframe1h
            } else {
                $timeframe1d = "NEUTRAL"
            }
            
            # Reasons
            $reasons = "Price change " + [string]::Format("{0:F2}", $priceChange) + "%; Volume: " + [string]::Format("{0:F0}", [double]$pair.quoteVolume)
            
            # Create signal object
            if ($signalType -eq "LONG") {
                $stopLoss = $price * 0.98
                $takeProfit = $price * 1.05
            } else {
                $stopLoss = $price * 1.02
                $takeProfit = $price * 0.95
            }
            
            $signal = @{
                id = $id
                symbol = $pair.symbol
                exchange = $exchange
                signal_type = $signalType
                strategy_name = "multi_exchange_analysis"
                price = $price
                entry_price = $price
                stop_loss = $stopLoss
                take_profit = $takeProfit
                rsi = $rsi
                ema9 = $ema9
                ema55 = $ema55
                ema200 = $ema200
                macd = $macd
                macd_signal = $macdSignal
                bb_upper = $bbUpper
                bb_lower = $bbLower
                atr = $atr
                volume_change = $volumeChange
                strength = $strength
                confidence = [Math]::Min(1, [Math]::Abs($strength) / 10)
                reasons = $reasons
                bos_detected = $bosDetected
                timeframe_1h = $timeframe1h
                timeframe_4h = $timeframe4h
                timeframe_1d = $timeframe1d
                onchain_available = $false
                is_closed = $false
                created_at = (Get-Date).AddMinutes(-(Get-Random -Minimum 1 -Maximum 30)).ToString("o")
                # TP/SL tracking fields
                current_status = "open"
                tp_hit_time = $null
                sl_hit_time = $null
                pnl_percentage = 0
                last_price = $price
                hit_price = $null
            }
            
            $signals += $signal
            $id++
        }
        catch {
            Write-Host "Error processing pair: $_"
            continue
        }
    }
    
    return $signals
}

# Fallback data function
function Get-FallbackData {
    return @(
            @{
                id = 1
                symbol = "BTCUSDT"
                exchange = "binance"
                signal_type = "LONG"
                strategy_name = "multi_exchange_analysis"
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
                reasons = "Fallback mock data - Live data fetch failed"
                bos_detected = $true
                timeframe_1h = "BULLISH"
                timeframe_4h = "BULLISH"
                timeframe_1d = "BULLISH"
                onchain_available = $false
                is_closed = $false
                created_at = (Get-Date).AddMinutes(-5).ToString("o")
            }
        )
}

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
            $result = Get-LiveCryptoData
            $data = @{
                signals = $result.signals
                total = $result.signals.Length
            }
            $json = $data | ConvertTo-Json -Depth 10
            $buffer = [System.Text.Encoding]::UTF8.GetBytes($json)
        }
        elseif ($url -eq "/api/stats") {
            $response.ContentType = "application/json"
            $result = Get-LiveCryptoData
            $liveData = $result.signals
            $winningSignals = ($liveData | Where-Object { $_.signal_type -eq "LONG" -and $_.strength -gt 0 }).Count
            $losingSignals = ($liveData | Where-Object { $_.signal_type -eq "SHORT" -and $_.strength -lt 0 }).Count
            
            $stats = @{
                stats = @{
                    total_signals = $liveData.Length
                    open_signals = $liveData.Length
                    closed_signals = 0
                    winning_signals = $winningSignals
                    losing_signals = $losingSignals
                    win_rate = if ($liveData.Length -gt 0) { [Math]::Round(($winningSignals / $liveData.Length) * 100, 2) } else { 0 }
                    signals_24h = $liveData.Length
                }
                last_scan = @{
                    binance_scanned = $result.binanceCount
                    mexc_scanned = $result.mexcCount
                    signals_found = $liveData.Length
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