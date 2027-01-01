# Runs a small AI model on your own laptop using llama.cpp (CPU only).
# First run needs internet. After that it works offline.
param([ValidateSet("small","better","qwen38","qwen38-4b","qwen38-9b")][string]$Size = "qwen38-4b")

$ErrorActionPreference = "Stop"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$ProgressPreference = "SilentlyContinue"

$models = @{
    qwen38 = "empero-ai/Qwen3.8-2B-Distill-GGUF:Q4_K_M"
    "qwen38-4b" = "empero-ai/Qwen3.8-4B-Distill-GGUF:Q4_K_M"
    "qwen38-9b" = "empero-ai/Qwen3.8-9B-Distill-GGUF:Q4_K_M"
    small  = "Qwen/Qwen2.5-0.5B-Instruct-GGUF:Q4_K_M"
    better = "Qwen/Qwen2.5-1.5B-Instruct-GGUF:Q4_K_M"
}

$free = (Get-Item $PSScriptRoot).PSDrive.Free / 1GB
Write-Host ("Free space: {0:N1} GB" -f $free)

# Approximate download sizes in GB
$sizes = @{ "qwen38-4b" = 2.8; "qwen38-9b" = 5.8; qwen38 = 1.3; better = 1; small = 0.5 }
if (-not (Test-Path (Join-Path $PSScriptRoot "models")) -and $free -lt ($sizes[$Size] + 1)) {
    Write-Warning ("This model needs about {0} GB free. The download may fail." -f ($sizes[$Size] + 1))
}

$bin = Join-Path $PSScriptRoot "bin"
$server = Get-ChildItem $bin -Recurse -Filter llama-server.exe -ErrorAction SilentlyContinue | Select-Object -First 1

if (-not $server) {
    if ($free -lt 3) { throw "Free up at least 3 GB first." }
    Write-Host "Downloading llama.cpp..."
    $releases = Invoke-RestMethod "https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=10"
    $asset = $releases.assets | Where-Object { $_.name -match "bin-win-cpu-x64\.zip$" } | Select-Object -First 1
    if (-not $asset) { throw "No Windows CPU build found. Check github.com/ggml-org/llama.cpp/releases" }
    $zip = Join-Path $PSScriptRoot "llama.zip"
    Invoke-WebRequest $asset.browser_download_url -OutFile $zip
    Expand-Archive $zip -DestinationPath $bin -Force
    Remove-Item $zip
    $server = Get-ChildItem $bin -Recurse -Filter llama-server.exe | Select-Object -First 1
}

# Keep the model files next to this script so they're easy to delete
$env:LLAMA_CACHE = Join-Path $PSScriptRoot "models"

Write-Host "Starting. When it says it's listening, open http://127.0.0.1:8080"
Write-Host "Press Ctrl+C to stop."
& $server.FullName -hf $models[$Size] --host 127.0.0.1 --port 8080 -c 4096 -t 2
