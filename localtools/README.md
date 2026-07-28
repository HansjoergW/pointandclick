# Local Tools Spritesheet Setup

To generate spritesheets using the `lpcg-builder` skill, you need to populate the `localtools/lpc-spritesheets` folder with the base assets.

## Installation Steps

1. **Clone the Universal LPC Character Generator** repository to a temporary location:
   ```bash
   git clone https://github.com/buxx/lpcg.git temp-lpcg
   ```
2. **Move the spritesheets** folder to `localtools`:
   ```bash
   # On Windows/PowerShell:
   Move-Item -Path temp-lpcg/spritesheets -Destination localtools/lpc-spritesheets

   # On Linux/macOS:
   mv temp-lpcg/spritesheets localtools/lpc-spritesheets
   ```
3. **Clean up** the temporary cloned folder:
   ```bash
   # On Windows/PowerShell:
   Remove-Item -Path temp-lpcg -Recurse -Force

   # On Linux/macOS:
   rm -rf temp-lpcg
   ```

After these steps, the directory structure should look like this:
```text
localtools/
├── lpc-spritesheets/
│   ├── body/
│   ├── torso/
│   └── ...
└── README.md
```
