from PIL import Image
import math, sys

# Configuration
LV_IMAGE_HEADER_MAGIC = 0x19
LV_COLOR_FORMAT_I1 = 0x07

def png_to_lvgl_bin(input_path, output_path, preview):
    # Load and convert to 1-bit
    img = Image.open(input_path)
    # If image has transparency (RGBA or LA)
    if img.mode in ("RGBA", "LA"):
        background = Image.new("RGB", img.size, (255, 255, 255))  # white background
        background.paste(img, mask=img.getchannel("A"))  # use alpha as mask
        img = background
    else:
        img = img.convert("RGB")

    # Now convert to grayscale and then to 1-bit
    img = img.convert("L")  # grayscale
    img = img.convert("1")
    if preview:
        img = img.resize([150, 150])
    w, h = img.size
    pixels = img.load()

    # Calculate stride (bytes per row)
    stride = (w + 7) // 8

    # Create header
    header = bytearray(12)
    header[0] = LV_IMAGE_HEADER_MAGIC
    header[1] = LV_COLOR_FORMAT_I1
    header[2] = header[3] = 0
    header[4] = w & 0xFF
    header[5] = (w >> 8) & 0xFF
    header[6] = h & 0xFF
    header[7] = (h >> 8) & 0xFF
    header[8] = stride & 0xFF
    header[9] = (stride >> 8) & 0xFF
    header[10] = header[11] = 0

    palette = bytearray(8)
    palette[0] = 0xFF
    palette[1] = 0xFF
    palette[2] = 0xFF
    palette[3] = 0x00 # white -> fully transparent

    palette[4] = 0x00
    palette[5] = 0x00
    palette[6] = 0x00
    palette[7] = 0xFF # black -> full opaque

    # Convert pixels to 1-bit packed data
    data = bytearray()
        
    for y in range(h):
        byte = 0
        bit_count = 0
        # Handle full width
        for x in range(w):
            pixel = pixels[x, y]
            bit = 0 if pixel == 255 else 1  # 0=white, 1=black
            byte = (byte << 1) | bit
            bit_count += 1
            if bit_count == 8:
                data.append(byte)
                byte = 0
                bit_count = 0
                
        # Handle remaining bits in last byte of row
        if bit_count > 0:
            byte <<= (8 - bit_count)
            data.append(byte)
            
        # Pad to stride if needed
        bytes_written = (w + 7) // 8
        while bytes_written < stride:
            data.append(0)  # Padding byte
            bytes_written += 1

    # Save as .bin file
    with open(output_path, "wb") as f:
        f.write(header)
        f.write(palette)
        f.write(data)

    print(f"Saved {output_path}")
    # print(f"Width: {w}, Height: {h}, Stride: {stride}, Total size: {len(header) + len(palette) + len(data)} bytes")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python convert.py <input.png> <output.bin>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    preview = False
    if len(sys.argv) >= 4:
        preview = True
    png_to_lvgl_bin(input_file, output_file, preview)