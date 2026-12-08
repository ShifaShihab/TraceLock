# TraceLock — EXE Build Guide

## Files Included

| File | Purpose |
|---|---|
| `tracelock.ico` | App icon (multi-resolution: 16×16 to 256×256) |
| `tracelock.spec` | PyInstaller build spec |
| `version_info.txt` | Windows EXE metadata (name, version, copyright) |
| `build.bat` | One-click build script |

---

## Quick Start

1. **Copy all 4 files into your project root** (same folder as `main.py`)

2. **Double-click `build.bat`** — it will:
   - Install PyInstaller + dependencies automatically
   - Build `TraceLock.exe` into the `dist/` folder

3. **Your EXE is at:** `dist\TraceLock.exe`

---

## Manual Build (if build.bat doesn't work)

Open a terminal in your project folder and run:

```bash
# Install PyInstaller
pip install pyinstaller

# Build the EXE
pyinstaller tracelock.spec --clean --noconfirm
```

---

## Important Notes

### Data files
The `data/` folder (cases.json, officers.json, etc.) is **NOT bundled** inside the EXE — it stays alongside it. When you distribute TraceLock:

```
📁 TraceLock_Release/
  ├── TraceLock.exe        ← the built exe
  └── data/                ← copy your data folder here
        ├── chain.json
        ├── cases.json
        ├── officers.json
        ├── admins.json
        ├── audit.json
        ├── inadmissible.json
        └── evidence/
```

> The app creates `data/` automatically on first run if it doesn't exist.

### If the EXE opens with a black console window
Make sure `console=False` is set in `tracelock.spec` (it already is).

### Antivirus false positives
PyInstaller EXEs sometimes trigger antivirus warnings. This is a known false positive. You can add an exception in Windows Defender or use UPX compression (`upx=True` is already enabled in the spec).

### Making it smaller
Add this to the spec's `excludes` list to trim unused packages:
```python
excludes=['matplotlib', 'numpy', 'scipy', 'pandas', 'pytest'],
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` at runtime | Add the module to `hiddenimports` in `tracelock.spec` |
| Icon not showing | Make sure `tracelock.ico` is in the project root |
| `data/` files not found | Place the `data/` folder next to `TraceLock.exe` |
| Build fails on `reportlab` | Run `pip install reportlab` manually first |
