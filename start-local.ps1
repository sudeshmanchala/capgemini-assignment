$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

$env:USER_SERVICE_URL = "http://127.0.0.1:8002"
$env:RESTAURANT_SERVICE_URL = "http://127.0.0.1:8003"
$env:MENU_SERVICE_URL = "http://127.0.0.1:8004"
$env:CART_SERVICE_URL = "http://127.0.0.1:8006"
$env:COUPON_SERVICE_URL = "http://127.0.0.1:8007"
$env:PAYMENT_SERVICE_URL = "http://127.0.0.1:8009"
$env:DELIVERY_SERVICE_URL = "http://127.0.0.1:8010"
$env:NOTIFICATION_SERVICE_URL = "http://127.0.0.1:8012"

$py = Join-Path (Split-Path -Parent $root) ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { $py = "python" }

$svcs = @(
    @("auth-service", 8001), @("user-service", 8002), @("restaurant-service", 8003),
    @("menu-service", 8004), @("search-service", 8005), @("cart-service", 8006),
    @("coupon-service", 8007), @("order-service", 8008), @("payment-service", 8009),
    @("delivery-service", 8010), @("review-service", 8011), @("notification-service", 8012)
)

$pids = @()
foreach ($s in $svcs) {
    $proc = Start-Process -FilePath $py -ArgumentList "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "$($s[1])" -WorkingDirectory (Join-Path $root "services\$($s[0])") -WindowStyle Hidden -PassThru
    $pids += $proc.Id
    Write-Host "Started $($s[0]) on http://127.0.0.1:$($s[1])/docs"
}

$fe = Start-Process -FilePath $py -ArgumentList "-m", "http.server", "8000", "--bind", "127.0.0.1", "-d", (Join-Path $root "frontend") -WindowStyle Hidden -PassThru
$pids += $fe.Id
Write-Host "Started QuickBite Web UI on http://127.0.0.1:8000"
$pids | Set-Content (Join-Path $root ".local-pids")
