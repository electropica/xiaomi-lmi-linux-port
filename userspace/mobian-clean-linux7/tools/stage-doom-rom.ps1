param([string]$Rom = (Join-Path $env:USERPROFILE 'Downloads\Doom (USA).sfc'))
$ErrorActionPreference = 'Stop'
$expected = 'D45E26EB10C323ECD480E5F2326B223E29264C3ADDE67F48F0D2791128E519E8'
if (-not (Test-Path -LiteralPath $Rom -PathType Leaf)) { throw "ROM absente : $Rom" }
$actual = (Get-FileHash -LiteralPath $Rom -Algorithm SHA256).Hash
if ($actual -ne $expected) { throw 'La ROM ne correspond pas à la copie Doom déjà vérifiée.' }
$target = Join-Path $PSScriptRoot '../recipe/overlays/lmi-private-games/Doom-USA.sfc'
Copy-Item -LiteralPath $Rom -Destination $target -ErrorAction Stop
if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $expected) { throw 'Vérification de la copie échouée.' }
Write-Output 'DOOM_PRIVATE_INPUT_STAGED_SHA256_OK'
