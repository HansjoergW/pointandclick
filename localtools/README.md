# Local Tools Spritesheet Setup

To generate LPC character spritesheets with `pac lpc-creator`, Scene Designer, or `pac sprite build`, populate `localtools/lpc-spritesheets/` using the automated CLI command:

```powershell
poetry run pac lpc setup
```

## What `pac lpc setup` Automates

1. Shallow-clones `sanderfrenken/Universal-LPC-Spritesheet-Character-Generator` into a temporary directory.
2. Flattens `universal/` subdirectories and imports all PNGs into `localtools/lpc-spritesheets/` (preserving extended >1344px animation sheets).
3. Copies upstream `CREDITS.csv` and license files (`LICENSE`, `cc-by-sa-3_0.txt`, `gpl-3_0.txt`) into `localtools/lpc-spritesheets/`.
4. Generates a transparent `832x1344` RGBA `background.png` required by `lpcg-build`.
5. Verifies directory integrity and generates initial example character spritesheets under `localtools/lpc-spritesheets/examples/`.
6. Cleans up temporary checkouts unconditionally.

### Useful Options

```powershell
# Install into a custom directory
poetry run pac lpc setup --assets-dir path/to/lpc-spritesheets

# Overwrite an existing populated directory
poetry run pac lpc setup --force

# Skip generating initial example character spritesheets
poetry run pac lpc setup --skip-examples
```

After running setup, the directory structure looks like:

```text
localtools/
├── lpc-spritesheets/
│   ├── background.png
│   ├── CREDITS.csv
│   ├── LICENSE
│   ├── body/
│   ├── head/
│   ├── torso/
│   ├── examples/
│   └── ...
└── README.md
```
