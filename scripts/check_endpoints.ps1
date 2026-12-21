param(
    [string]$ConfigPath = "config/targets.json"
)

if (-not (Test-Path $ConfigPath)) {
    Write-Error "Config file not found: $ConfigPath"
    exit 1
}

$config = Get-Content $ConfigPath -Raw | ConvertFrom-Json

foreach ($target in $config.targets) {
    $name = $target.name
    switch ($target.type) {
        "http" {
            try {
                $resp = Invoke-WebRequest -Uri $target.url -TimeoutSec 5 -UseBasicParsing
                Write-Host "[UP]   $name (HTTP $($resp.StatusCode))" -ForegroundColor Green
            } catch {
                Write-Host "[DOWN] $name ($($_.Exception.Message))" -ForegroundColor Red
            }
        }
        "dns" {
            try {
                $dns = Resolve-DnsName -Name $target.host -ErrorAction Stop | Select-Object -First 1
                Write-Host "[UP]   $name (DNS -> $($dns.IPAddress))" -ForegroundColor Green
            } catch {
                Write-Host "[DOWN] $name (DNS resolution failed)" -ForegroundColor Red
            }
        }
        "tcp" {
            $res = Test-NetConnection -ComputerName $target.host -Port $target.port -WarningAction SilentlyContinue
            if ($res.TcpTestSucceeded) {
                Write-Host "[UP]   $name (TCP $($target.port) open)" -ForegroundColor Green
            } else {
                Write-Host "[DOWN] $name (TCP $($target.port) unreachable)" -ForegroundColor Red
            }
        }
    }
}
