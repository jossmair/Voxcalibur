param(
    [Parameter(Mandatory)][string]$ApplicationRoot,
    [Parameter(Mandatory)][string]$OutputPath
)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path -LiteralPath $ApplicationRoot).Path
$Repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$Output = [IO.Path]::GetFullPath($OutputPath)
if (Test-Path -LiteralPath $Output) { throw 'Refusing to overwrite an existing Store candidate.' }
if (-not (Test-Path -LiteralPath (Join-Path $Root 'Voxcalibur.exe') -PathType Leaf)) {
    throw 'Build the verified application first.'
}
$Version = (& python -c "from app import __version__;print(__version__)").Trim()
if ($LASTEXITCODE -ne 0 -or $Version -ne '1.4.4') { throw 'Unexpected app version.' }
$Stage = Join-Path ([IO.Path]::GetTempPath()) ('voxcalibur-icons-' + [Guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $Stage | Out-Null
# Hardlinks avoid duplicating the offline model bundle; no source files are edited.
@'
from pathlib import Path
import os, shutil, sys
src, dst = map(Path, sys.argv[1:])
for p in src.rglob("*"):
    if p.is_symlink(): raise RuntimeError(f"Unexpected symlink in application: {p}")
    t = dst / p.relative_to(src)
    if p.is_dir():
        t.mkdir(parents=True, exist_ok=True)
    elif p.is_file():
        t.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(p, t)
        except OSError:
            shutil.copy2(p, t)
'@ | python - $Root $Stage
if ($LASTEXITCODE -ne 0) { throw 'Cannot prepare isolated package assets.' }
try {
    foreach ($name in 'README.md','LICENSE') {
        $target = Join-Path $Stage $name
        if (-not (Test-Path -LiteralPath $target)) { Copy-Item -LiteralPath (Join-Path $Repo $name) -Destination $target }
    }
    foreach ($name in 'App.png','Tile.png','StoreLogo.png','AppxManifest.xml','VoxcaliburStartup.exe') {
        if (Test-Path -LiteralPath (Join-Path $Stage $name)) { throw "Unexpected existing Store-only asset: $name" }
    }
    @'
from pathlib import Path
from PIL import Image
import sys
master, target = map(Path, sys.argv[1:])
icon = Image.open(master).convert("RGBA")
assert icon.width == icon.height
assert icon.getextrema()[3][0] == 0
for name, dim in {"StoreLogo.png":50, "Tile.png":150, "App.png":44}.items():
    icon.resize((dim, dim), Image.Resampling.LANCZOS).save(target / name)
'@ | python - (Join-Path $Repo 'assets/voxcalibur-emblem.png') $Stage
    if ($LASTEXITCODE -ne 0) { throw 'Cannot render package logos.' }
    $manifest = @"
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10" xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10" xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities" IgnorableNamespaces="uap rescap">
  <Identity Name="JossTice.Voxcalibur" Publisher="CN=2728E0D5-AEAA-431C-B6C2-77D70B4C34FB" Version="$Version.0" ProcessorArchitecture="x64" />
  <Properties><DisplayName>Voxcalibur</DisplayName><PublisherDisplayName>JossTice</PublisherDisplayName><Logo>StoreLogo.png</Logo></Properties>
  <Dependencies><TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.19041.0" MaxVersionTested="10.0.26100.0" /></Dependencies>
  <Resources><Resource Language="fr-FR"/><Resource Language="en-US"/><Resource Language="es-ES"/><Resource Language="it-IT"/></Resources>
  <Applications>
    <Application Id="Voxcalibur" Executable="Voxcalibur.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="Voxcalibur" Description="Dictée vocale locale" BackgroundColor="#190e08" Square150x150Logo="Tile.png" Square44x44Logo="App.png" />
    </Application>
  </Applications>
  <Capabilities><rescap:Capability Name="runFullTrust"/><DeviceCapability Name="microphone"/></Capabilities>
</Package>
"@
    Set-Content -LiteralPath (Join-Path $Stage 'AppxManifest.xml') -Value $manifest -Encoding utf8
    & (Join-Path $PSScriptRoot 'stage-startup.ps1') -PackageRoot $Stage
    if (-not (Test-Path -LiteralPath (Join-Path $Stage 'VoxcaliburStartup.exe') -PathType Leaf)) { throw 'StartupTask helper missing.' }
    $sdk = Join-Path ${env:ProgramFiles(x86)} 'Windows Kits/10/bin'
    $makeappx = Get-ChildItem -LiteralPath $sdk -Directory | Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName 'x64/MakeAppx.exe' } | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    if (-not $makeappx) { throw 'Windows SDK MakeAppx.exe not found.' }
    & $makeappx pack /d $Stage /p $Output
    if ($LASTEXITCODE -ne 0) { throw 'MakeAppx validation failed.' }
    @'
from pathlib import Path
from PIL import Image
from io import BytesIO
import hashlib, sys, zipfile, xml.etree.ElementTree as ET
package, repo = map(Path, sys.argv[1:])
with zipfile.ZipFile(package) as z:
    names = set(z.namelist())
    assert {"AppxManifest.xml", "Voxcalibur.exe", "VoxcaliburStartup.exe", "StoreLogo.png", "Tile.png", "App.png", "_internal/assets/voxcalibur.ico"} <= names
    manifest = ET.fromstring(z.read("AppxManifest.xml"))
    f = "{http://schemas.microsoft.com/appx/manifest/foundation/windows10}"
    desktop = "{http://schemas.microsoft.com/appx/manifest/desktop/windows10}"
    assert manifest.find(f+"Identity").attrib["Version"] == "1.4.4.0"
    assert manifest.find(f+"Identity").attrib["Name"] == "JossTice.Voxcalibur"
    task = manifest.find(".//"+desktop+"StartupTask")
    assert task is not None and task.get("Enabled") == "false"
    master = Image.open(repo/"assets/voxcalibur-emblem.png").convert("RGBA")
    for name, dim in {"StoreLogo.png":50, "Tile.png":150, "App.png":44}.items():
        actual = Image.open(BytesIO(z.read(name))).convert("RGBA")
        expected = master.resize((dim, dim), Image.Resampling.LANCZOS)
        assert actual.tobytes() == expected.tobytes()
    assert z.read("_internal/assets/voxcalibur.ico") == (repo/"assets/voxcalibur.ico").read_bytes()
    assert not any(n.lower().endswith("settings.json") and "preferences/" in n.lower() for n in names)
with package.open("rb") as stream:
    digest = hashlib.file_digest(stream, "sha256").hexdigest()
Path(str(package)+".sha256").write_text(f"{digest}  {package.name}\n", encoding="ascii")
print(digest)
'@ | python - $Output $Repo
    if ($LASTEXITCODE -ne 0) { throw 'Store package verification failed.' }
} finally {
    # Never remove a path outside the unique runner temp directory.
    $safe = (Get-Item -LiteralPath ([IO.Path]::GetTempPath()) -Force).FullName.TrimEnd('\','/')
    $actual = (Get-Item -LiteralPath $Stage -Force).FullName
    if ([IO.Path]::GetDirectoryName($actual) -ine $safe -or
        [IO.Path]::GetFileName($actual) -notmatch '^voxcalibur-icons-[0-9a-f-]{36}$') { throw 'Unexpected staging path; refusing cleanup.' }
    Remove-Item -LiteralPath $actual -Recurse -Force
}
