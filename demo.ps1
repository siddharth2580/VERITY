# VERITY demo script
function Step($title) {
    Write-Host ""
    Write-Host "=== $title ===" -ForegroundColor Cyan
}

Write-Host "VERITY - A Product by Siddharth Production"

Step "1) Check a valid program"
py -m src.cli check examples/hello.vty --format json

Step "2) Check an invalid program (an error is expected)"
py -m src.cli check examples/invalid_type.vty --format json

Step "3) Build a native executable"
py -m src.cli build examples/safe_divide.vty
if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed, demo stopped." -ForegroundColor Red
    exit 1
}

Step "4) Run it (expected exit code: 5)"
.\examples\safe_divide.exe
Write-Host "Exit code: $LASTEXITCODE"

Step "5) Run the test suite"
py -m pytest tests -q