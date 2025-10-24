import os
import json
import xml.etree.ElementTree as ET
import subprocess

GLOBALS_PATH = "globals.xml"
SCREENS_PATH = "screens"
CONVERT_SCRIPT = "convert.py"


def load_globals():
    """Parse globals.xml and return dict of global images excluding images/core/"""
    tree = ET.parse(GLOBALS_PATH)
    root = tree.getroot()

    images = {}
    for data in root.findall(".//images/data"):
        name = data.get("name")
        src_path = data.get("src_path")
        if not src_path.startswith("images/core/"):
            images[name] = src_path
    return images


def convert_image(src_path, dest_path, preview = False):
    """Run external conversion script to generate .bin file."""
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    try:
        if preview:
            subprocess.run(
                ["python3", CONVERT_SCRIPT, src_path, dest_path, "preview"],
                check=True
            )
        else:
            subprocess.run(
                ["python3", CONVERT_SCRIPT, src_path, dest_path],
                check=True
            )
        print(f"⚙️  Converted {src_path} → {dest_path}")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error converting {src_path}: {e}")
    except FileNotFoundError:
        print(f"❌ Missing convert.py or Python executable!")


def process_folder(dirpath, global_images):
    """Process one folder: detect image usage, update info.json, convert assets."""
    xml_files = [f for f in os.listdir(dirpath) if f.endswith(".xml")]
    if not xml_files:
        return

    folder_rel_path = os.path.relpath(dirpath, SCREENS_PATH)
    matched_images = set()

    # Check XMLs for image usage
    for xml_file in xml_files:
        xml_path = os.path.join(dirpath, xml_file)
        with open(xml_path, "r", encoding="utf-8") as f:
            content = f.read()
            for name, src_path in global_images.items():
                if f'="{name}"' in content:
                    matched_images.add(name)


    info_path = os.path.join(dirpath, "info.json")
    info_data = {}

    if os.path.exists(info_path):
        try:
            with open(info_path, "r", encoding="utf-8") as f:
                info_data = json.load(f)
        except json.JSONDecodeError:
            pass  # reset if invalid

    if matched_images:

        # Add images to JSON
        image_entries = [f"C:/faces/{folder_rel_path}/{name}.bin" for name in sorted(matched_images)]
        info_data["images"] = image_entries

        with open(info_path, "w", encoding="utf-8") as f:
            json.dump(info_data, f, indent=4)
        print(f"✅ Updated {info_path} with {len(matched_images)} image(s)")

        # Convert each matched image to .bin
        for name in matched_images:
            src_path = global_images[name]
            dest_bin = os.path.join(dirpath, f"{name}.bin")
            convert_image(src_path, dest_bin)

    # Convert preview.png if exists
    preview_png = os.path.join(dirpath, "preview.png")
    if os.path.exists(preview_png):
        preview_bin = os.path.join(dirpath, "preview.bin")
        convert_image(preview_png, preview_bin, True)
        info_data["preview"] = f"C:/faces/{folder_rel_path}/preview.bin"
    
    with open(info_path, "w", encoding="utf-8") as f:
        json.dump(info_data, f, indent=4)
    print(f"✅ Updated {info_path}")

def scan_screens(global_images):
    """Recursively walk /screens/ and process each subfolder."""
    for dirpath, _, _ in os.walk(SCREENS_PATH):
        process_folder(dirpath, global_images)


def main():
    global_images = load_globals()
    print(f"Loaded {len(global_images)} global images (excluding images/core/)")
    scan_screens(global_images)


if __name__ == "__main__":
    main()
