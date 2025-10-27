# Watchy Faces

Custom watchfaces for the **Chronos Watchy** firmware, powered by [`LVGL’s XML`](https://docs.lvgl.io/master/details/xml/xml/overview.html#xml-overview) runtime feature**.

## Watchfaces

Explore watchfaces here [`Watchfaces List`](screens/README.md)

## How to Create a Watchface

Follow these steps to design and package your own watchface.

### 1. Open the Project
Open the project using [**LVGL Pro**](https://pro.lvgl.io/).

### 2. Create a Screen Folder
- Inside the `screens` folder, create a new folder for your watchface.  
- Add an XML file with the **same name** as the folder.

### 3. Design the Screen
- Edit the screen layout as desired.  
- Use available **subjects** to display dynamic data (time, date, steps, etc.).

### 4. Add Images and Fonts
- Place all **images** and **fonts** in their respective folders.  
- Reference them in [`globals.xml`](globals.xml).

#### Images
If your image is in color, convert it to a 1-bit format using [**DitherIt**](https://ditherit.com/) before adding it to the images folder.  
- Use the **I1** format:

```xml
<data name="img_froggy" src_path="images/img_froggy.png" color_format="i1" />
```

#### Fonts

- Use the `bin` format with `bpp="2"` and `as_file="false"`.
- (`as_file="true"` may cause LVGL Pro to crash when compiling.)

```xml
<bin name="Segment_60" size="60" src_path="fonts/seven-segment.ttf"
     bpp="2" range="0x30-0x39" symbols="°" as_file="false" />
```

##### Recommended ranges:

- Numbers only: `0x30–0x39` — reduces space usage.
- Full range: `0x20–0x7F` — includes letters and symbols.

### 5. Generate a Preview

- Open [`test.xml`](test.xml) and set the view to your current screen as well as the screenshot path.
- In `LVGL Pro` → `Tests` tab (bottom-right), click `Play` to generate a preview image.
- Ensure you Export Code and Recompile before proceeding. (Skip if you'll use the cli)

### 6. Build the Watchface Package

Run the `create.py` script to generate a `.zip` file of your watchface ready for upload.
```shell
python3 create.py
```

### 7. Upload to Your Device

- Upload your watchface at [`https://chronos.ke/manager`](https://chronos.ke/manager)
- After the upload completes: 
    - Refresh the page to disconnect.
    - This allows the device to safely return to sleep mode.

## Notes & Warnings

If your watchface uses custom fonts, run the [`create.py`](create.py) script with the CLI option.
```shell
python3 create.py cli
```
This requires `lved-cli.js` and `lvgl-resources.zip` on the root folder.
Download them from [`LVGL Pro website`](https://pro.lvgl.io/#download)

This step is required because `as_file="true"` causes issues when compiling in LVGL Pro.

The CLI script automatically:
- Temporarily switches `as_file to "true"` to generate the font files.
- Restores it back to `"false"` for compatibility with LVGL Pro.