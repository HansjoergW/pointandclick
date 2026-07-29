# Local Tools Spritesheet Setup

To generate spritesheets using the `lpcg-builder` skill, you need to populate the `localtools/lpc-spritesheets` folder with the base assets.

## Installation Steps

1. **Clone the Universal LPC Character Generator** repository to a temporary location:

   ```bash
   git clone https://github.com/buxx/lpcg.git temp-lpcg
   ```

2. **Clone the officzal LPC Asset Repository**

   ```bash
   git clone https://github.com/sanderfrenken/Universal-LPC-Spritesheet-Character-Generator.git
   ```

3. **Convert the official LPC Asset Repository**

   ```python
   poetry run python localtools/lpcg/import_from_ulpcscg.py --ulpcscg-spritesheets-path localtools/Universal-LPC-Spritesheet-Character-Generator/spritesheets --lpcg-spritesheets-path localtools/lpc-spritesheets
   ```

Attention: python 3.13 and higher need to install  "pip install standard-imghdr"
Attention: size check in the file was deacivated, failing credits entry was skipped

There needs to be a CREDITS.csv file

4. **Clean the checkout directories**

After these steps, the directory structure should look like this:

```text
localtools/
├── lpc-spritesheets/
│   ├── body/
│   ├── torso/
│   └── ...
└── README.md
```
