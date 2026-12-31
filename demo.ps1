Write-Host "A Product by Siddharth Production"
Write-Host ""
Write-Host "=== VERITY DEMO ==="
Write-Host ""
Write-Host "1) Check valid program:"
py -m src.cli check examples/hello.vty --format json
Write-Host ""
Write-Host "2) Check invalid program (should fail):"
py -m src.cli check examples/invalid_type.vty --format json
Write-Host ""
Write-Host "3) Build native executable:"
py -m src.cli build examples/safe_divide.vty
Write-Host ""
Write-Host "4) Run native executable:"
.\examples\safe_divide.exe
Write-Host "Exit code: $LASTEXITCODE"
Write-Host ""
Write-Host "5) Run test suite:"
py -m pytest tests -q