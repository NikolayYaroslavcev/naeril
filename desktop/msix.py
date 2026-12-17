"""MSIX для Microsoft Store из готовой Windows-сборки (сначала `npm run dist`).
Подписывать не нужно: Store подписывает сам. Значения Identity – из Partner Center → игра → Product identity:
  python desktop/msix.py "Package/Identity/Name" "Package/Identity/Publisher" "Package/Properties/PublisherDisplayName"
Итог: dist/naeril.msix"""
import shutil, subprocess, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'dist' / 'desktop' / 'Naeril-win32-x64'
LAYOUT = ROOT / 'dist' / 'msix-layout'
OUT = ROOT / 'dist' / 'naeril.msix'
ICON = ROOT / 'store' / 'out' / 'icon512.png'
MAKEAPPX = 'C:/Program Files (x86)/Windows Kits/10/bin/10.0.19041.0/x64/makeappx.exe'
VERSION = '1.0.0.0'  # последняя цифра в Store всегда 0

name, publisher, publisher_name = sys.argv[1:4]

shutil.rmtree(LAYOUT, ignore_errors=True)
shutil.copytree(SRC, LAYOUT)
(LAYOUT / 'Assets').mkdir()
icon = Image.open(ICON).convert('RGBA')
for file, size in {'StoreLogo.png': (50, 50), 'Square44x44Logo.png': (44, 44), 'Square150x150Logo.png': (150, 150),
                   'Square44x44Logo.targetsize-256_altform-unplated.png': (256, 256)}.items():
    icon.resize(size, Image.LANCZOS).save(LAYOUT / 'Assets' / file)
wide = Image.new('RGBA', (310, 150), (0, 0, 0, 0))
wide.paste(icon.resize((150, 150), Image.LANCZOS), (80, 0))
wide.save(LAYOUT / 'Assets' / 'Wide310x150Logo.png')

(LAYOUT / 'AppxManifest.xml').write_text(f'''<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
         xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
         xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
         IgnorableNamespaces="uap rescap">
  <Identity Name="{name}" Publisher="{publisher}" Version="{VERSION}" ProcessorArchitecture="x64" />
  <Properties>
    <DisplayName>Naeril: A Thousand-Year Journey</DisplayName>
    <PublisherDisplayName>{publisher_name}</PublisherDisplayName>
    <Logo>Assets\\StoreLogo.png</Logo>
  </Properties>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.26100.0" />
  </Dependencies>
  <Resources>
    <Resource Language="en-us" /><Resource Language="ru-ru" /><Resource Language="tr-tr" />
  </Resources>
  <Applications>
    <Application Id="Naeril" Executable="Naeril.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="Naeril" Description="Naeril: A Thousand-Year Journey"
          BackgroundColor="transparent" Square150x150Logo="Assets\\Square150x150Logo.png" Square44x44Logo="Assets\\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\\Wide310x150Logo.png" />
      </uap:VisualElements>
    </Application>
  </Applications>
  <Capabilities>
    <rescap:Capability Name="runFullTrust" />
  </Capabilities>
</Package>
''', encoding='utf-8')

OUT.unlink(missing_ok=True)
subprocess.run([MAKEAPPX, 'pack', '/d', str(LAYOUT), '/p', str(OUT), '/o'], check=True, stdout=subprocess.DEVNULL)
print(OUT, round(OUT.stat().st_size / 2**20), 'МБ')
