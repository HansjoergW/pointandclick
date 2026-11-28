import argparse
import json
import os
import subprocess
import sys


def main():
  parser = argparse.ArgumentParser(
      description="Python Wrapper für lpcg-build zur JSON-basierten Sprite-Generierung"
  )
  parser.add_argument(
      "--config",
      required=True,
      help="Pfad zur Charakter-JSON-Konfigurationsdatei",
  )
  args = parser.parse_args()

  # 1. JSON-Datei prüfen und laden
  if not os.path.exists(args.config):
    print(f"Fehler: Konfigurationsdatei '{args.config}' nicht gefunden.", file=sys.stderr)
    sys.exit(1)

  with open(args.config, "r", encoding="utf-8") as f:
    try:
      config = json.load(f)
    except json.JSONDecodeError as e:
      print(f"Fehler beim Parsen der JSON-Datei: {e}", file=sys.stderr)
      sys.exit(1)

  assets_dir = config.get("assets_dir", "./spritesheets")
  output_path = config.get("output_path")
  layers = config.get("layers", [])

  if not output_path:
    print("Fehler: 'output_path' fehlt im JSON.", file=sys.stderr)
    sys.exit(1)

  if not layers or not isinstance(layers, list):
    print("Fehler: 'layers' muss ein befülltes Array im JSON sein.", file=sys.stderr)
    sys.exit(1)

  # 2. Zielordner automatisch anlegen
  output_dir = os.path.dirname(output_path)
  if output_dir:
    os.makedirs(output_dir, exist_ok=True)

  # 3. CLI-Befehl zusammenbauen: lpcg-build <ASSETS_DIR> "<LAYER_1>" ... <OUTPUT_PNG>
  cmd = ["lpcg-build", assets_dir] + layers + [output_path]

  print(f"[LPC-Builder] Führe aus: {' '.join(cmd)}")

  # 4. lpcg-build im System aufrufen
  try:
    result = subprocess.run(
      cmd, 
    check=True, 
    capture_output=True, 
    text=True, 
    encoding="utf-8",
    errors="replace"
    )
    if result.stdout:
      # Encode and print safely on Windows consoles
      try:
          print(f"[LPC-Builder Output]: {result.stdout.strip()}")
      except UnicodeEncodeError:
          print(f"[LPC-Builder Output]: {result.stdout.encode('ascii', 'replace').decode('ascii').strip()}")
  except FileNotFoundError:
    print(
        "Fehler: 'lpcg-build' wurde nicht im PATH gefunden. Bitte Rust/lpcg installieren ('cargo install lpcg').",
        file=sys.stderr,
    )
    sys.exit(1)
  except subprocess.CalledProcessError as e:
    # Safely print stderr
    stderr_output = e.stderr or ""
    try:
        print(f"Fehler bei der Sprite-Generierung:\n{stderr_output}", file=sys.stderr)
    except UnicodeEncodeError:
        print(f"Fehler bei der Sprite-Generierung:\n{stderr_output.encode('ascii', 'replace').decode('ascii')}", file=sys.stderr)
    sys.exit(1)

  # 5. Output-Validierung
  if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
    print(
        f"[LPC-Builder Erfolg] Spritesheet generiert: {output_path} ({os.path.getsize(output_path)} Bytes)"
    )
    # 6. Companion YAML Manifest generieren
    try:
        from pacframework.cli.commands.sprite import generate_lpc_manifest_dict
        import yaml
        character_id = config.get("character_id", os.path.splitext(os.path.basename(output_path))[0])
        manifest_path = os.path.join(os.path.dirname(output_path), f"{character_id}.yaml")
        manifest_data = generate_lpc_manifest_dict(character_id=character_id, image_filename=os.path.basename(output_path))
        with open(manifest_path, "w", encoding="utf-8", newline="\n") as mf:
            yaml.safe_dump(manifest_data, mf, sort_keys=False)
        print(f"[LPC-Builder Erfolg] Companion Manifest generiert: {manifest_path}")
    except Exception as me:
        print(f"[LPC-Builder Warnung] Manifest konnte nicht generiert werden: {me}", file=sys.stderr)
  else:
    print(f"Fehler: Ausgabedatei '{output_path}' wurde nicht oder leer erzeugt.", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
  main()