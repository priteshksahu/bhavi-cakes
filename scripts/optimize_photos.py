"""Build web-sized JPEGs and src/gallery.js from the original cake photos.

Originals live in root category folders and are gitignored (they are phone-sized).
The `categories/` folder is reserved for category carousel cover images.
Compressed copies are written to public/photos/sm and public/photos/lg.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT_SM = ROOT / "public" / "photos" / "sm"
OUT_LG = ROOT / "public" / "photos" / "lg"
GALLERY_JS = ROOT / "src" / "gallery.js"

CATEGORY_LABELS = {
    "aniversery cakes": "Anniversary Cakes",
    "babies cakes": "Baby Cakes",
    "birthday cakes": "Birthday Cakes",
    "boys cakes": "Boys Cakes",
    "browniee": "Brownies",
    "chocolate cakes": "Chocolate Cakes",
    "cup cakes": "Cup Cakes",
    "dry fruits cake": "Dry Fruits Cake",
    "flower cakes": "Flower Cakes",
    "fruit cakes": "Fruit Cakes",
    "glaze cakes": "Glaze Cakes",
    "multi tier cakes": "Multi-Tier Cakes",
    "new year cakes": "New Year Cakes",
    "photo print cakes": "Photo Print Cakes",
    "princess cakes": "Princess Cakes",
    "red valvet cake": "Red Velvet Cake",
    "theme cakes": "Theme Cakes",
}
NON_CATEGORY_DIRS = {
    ".git",
    ".github",
    "_sheets",
    "categories",
    "dist",
    "node_modules",
    "public",
    "scripts",
    "src",
}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

# filename, title, descriptive tags, alt; folder names define product categories.
# Product tags are only used where the photo clearly shows the category.
# Other tags describe the design or occasion.
# tags: birthday, anniversary, designer, kids, chocolate, floral, bakery, occasion, cupcake, brownie, photo-print
META: dict[str, tuple[str, list[str], str]] = {
    "IMG-20261220-WA0153.jpg": ("Yellow character cake", ["birthday", "kids", "designer"], "Bright yellow character cake with piped rosettes"),
    "IMG-20261220-WA0154.jpg": ("White butterfly cake", ["designer", "occasion"], "White celebration cake decorated with purple butterflies"),
    "IMG-20261220-WA0183.jpg": ("Drip cake with a message", ["birthday", "chocolate", "designer"], "White drip cake with a hand-placed red message"),
    "IMG-20261220-WA0228.jpg": ("Teachers’ Day floral cake", ["occasion", "floral"], "Cream floral cake made for Teachers’ Day"),
    "IMG-20261220-WA0229.jpg": ("Third birthday cake", ["birthday", "kids"], "White birthday cake with a gold third-birthday topper"),
    "IMG-20261220-WA0252.jpg": ("Rose and pearl cake", ["anniversary", "floral", "designer"], "White textured cake with a red rose, pearls, and a portrait topper"),
    "IMG-20261220-WA0253.jpg": ("Cake for Mummy and Papa", ["birthday", "occasion"], "Illustrated birthday cake made for parents"),
    "IMG_20261220_134415.jpg": ("Blue car cake", ["birthday", "kids", "designer"], "Two-tier blue birthday cake with a car topper and stars"),
    "IMG_20261220_134536.jpg": ("Baby celebration cake", ["birthday", "kids"], "Pink and blue baby celebration cake with character toppers"),
    "IMG_20261220_134723.jpg": ("Soft yellow cake", ["birthday"], "Simple yellow buttercream celebration cake"),
    "IMG_20261220_135223.jpg": ("Lilac fairy cake", ["birthday", "kids", "designer"], "Two-tier lilac cake with a fairy topper"),
    "IMG_20261220_135700.jpg": ("Anniversary cake with roses", ["anniversary", "floral", "designer"], "Two-tier anniversary cake with red roses and a couple topper"),
    "IMG_20261220_135900.jpg": ("Black, white, and gold cake", ["birthday", "chocolate", "designer"], "Black, white, and gold celebration cake"),
    "IMG_20261220_140038.jpg": ("Pink princess cake", ["birthday", "kids", "designer"], "Pink princess cake with a tiara and a pom-pom arch"),
    "IMG_20261220_140417.jpg": ("Blue mermaid cake", ["birthday", "kids", "designer"], "Blue mermaid-themed birthday cake"),
    "IMG_20261220_140526.jpg": ("Number cakes", ["birthday", "kids", "designer"], "Set of number cakes arranged for a birthday"),
    "IMG_20261220_140825.jpg": ("Blue character cake", ["birthday", "kids"], "Bright blue character-themed birthday cake"),
    "IMG_20261220_140904.jpg": ("Peach floral cake", ["floral", "designer"], "Peach and white cake finished with roses"),
    "IMG_20261220_140944.jpg": ("Half-birthday cake", ["birthday", "kids", "designer"], "Half-birthday cake in a formal black-and-white theme"),
    "IMG_20261220_141207.jpg": ("Peach butterfly cake", ["birthday", "floral", "kids"], "Peach rosette cake decorated with butterflies"),
    "IMG_20261220_141312.jpg": ("Blue cloud cake", ["birthday", "kids"], "Blue cloud cake with butterflies and balloons"),
    "IMG_20261220_141437.jpg": ("Pink heart cake", ["birthday", "floral", "designer"], "Pink birthday cake with hearts and fresh-looking sugar flowers"),
    "IMG_20261220_141542.jpg": ("Star-topped birthday cake", ["birthday", "kids"], "White birthday cake topped with stars"),
    "IMG_20261220_141632.jpg": ("Butterfly message cake", ["birthday", "floral", "designer"], "White butterfly cake with a personal message on the board"),
    "IMG_20261220_141713.jpg": ("Lilac swirl cake", ["birthday", "designer"], "Lilac swirl cake with butterflies and silver balloons"),
    "IMG_20261220_141821.jpg": ("Cloud and bear cake", ["birthday", "kids", "designer"], "Two-tier white cake with a bear, clouds, and stars"),
    "IMG_20261220_141854.jpg": ("White and gold umbrella cake", ["birthday", "designer"], "White and gold cake with a small umbrella topper"),
    "IMG_20261220_142222.jpg": ("Ribbon and rose cake", ["birthday"], "White cake tied with red ribbons and tiny roses"),
    "IMG_20261220_143239.jpg": ("Heart cut-out cake", ["birthday", "designer"], "White cake with a heart cut-out and balloon clusters"),
    "IMG_20261220_143334.jpg": ("Love-you heart cake", ["anniversary", "designer"], "White cake scattered with red hearts and a love message"),
    "IMG_20261220_143421.jpg": ("Brownie box", ["bakery", "brownie"], "Chocolate brownies packed in gift boxes"),
    "IMG_20261220_143455.jpg": ("White and gold name cake", ["birthday", "designer"], "White celebration cake with gold accents and a name"),
    "IMG_20261220_143648.jpg": ("Umbrella topper cake", ["birthday", "kids"], "White drip cake with a colourful umbrella topper"),
    "IMG_20261220_143727.jpg": ("Lilac cake for Mom", ["occasion", "floral"], "Lilac floral cake made for Mom"),
    "IMG_20261220_144043.jpg": ("Black and gold square cake", ["anniversary", "chocolate", "designer"], "Square black-and-gold cake with a monogram"),
    "IMG_20261220_144113.jpg": ("Garden kids cake", ["birthday", "kids"], "Kids cake with a garden scene and character toppers"),
    "IMG_20261220_144210.jpg": ("Red heart cake", ["anniversary", "designer"], "White and red heart cake finished with a gold ribbon"),
    "IMG_20261220_144354.jpg": ("Photo-print cake", ["photo-print", "birthday", "designer"], "Blue-rimmed photo-print birthday cake"),
    "IMG_20261220_144456.jpg": ("Cake for Dad", ["birthday", "occasion"], "White birthday cake made for Dad"),
    "IMG_20261220_144546.jpg": ("Alphabet block cake", ["birthday", "kids", "designer"], "Name spelled out in alphabet-block cakes"),
    "IMG_20261220_144848.jpg": ("Blush crown cake", ["birthday", "designer"], "Two-tier blush cake with a crown motif"),
    "IMG_20261220_144900.jpg": ("Caramel drip cake", ["birthday", "chocolate"], "Caramel drip cake with cream rosettes"),
    "IMG_20261220_144942.jpg": ("Pink teddy cake", ["birthday", "kids"], "Pink drip cake topped with a teddy"),
    "IMG_20261220_145002.jpg": ("Princess cake with a tiara", ["birthday", "kids", "designer"], "Pink princess cake with a tiara, butterflies, and a pom-pom arch"),
    "IMG_20261220_145058.jpg": ("Pearl cake with red roses", ["anniversary", "floral", "designer"], "White pearl-textured cake with red roses"),
    "IMG_20261220_145136.jpg": ("Two-tier rose cake", ["anniversary", "floral", "designer"], "Two-tier white cake with gold pearls and red roses"),
    "IMG_20261220_145207.jpg": ("Blue rosette cake", ["birthday", "designer"], "Blue and white rosette celebration cake"),
    "IMG_20261220_145222.jpg": ("Gold heart anniversary cake", ["anniversary", "floral", "designer"], "White and gold anniversary cake with heart toppers"),
    "IMG_20261220_145233.jpg": ("Yellow princess cake", ["birthday", "kids", "designer"], "Yellow princess cake with a tiara and a mermaid topper"),
    "IMG_20261220_145257.jpg": ("Assorted cupcakes", ["cupcake", "bakery"], "Tray of assorted homemade cupcakes"),
    "IMG_20261220_145344.jpg": ("Pink rosette celebration cake", ["occasion", "designer"], "Tall pink rosette cake for a shared celebration"),
    "IMG_20261220_145354.jpg": ("Red rose celebration cake", ["anniversary", "floral"], "White and gold cake crowned with deep red roses"),
    "IMG_20261220_145406.jpg": ("Chocolate shard cake", ["birthday", "chocolate"], "Celebration cake finished with chocolate shards and flowers"),
    "IMG_20261220_145544.jpg": ("Superhero cake", ["birthday", "kids", "designer"], "Blue superhero-themed birthday cake"),
    "IMG_20261220_145602.jpg": ("Silhouette celebration cake", ["occasion", "designer"], "White celebration cake with a silhouette topper"),
    "IMG_20261220_145615.jpg": ("Nut brownies", ["bakery", "brownie"], "Chocolate brownies topped with nuts"),
    "IMG_20261220_145625.jpg": ("Two-tier rose cake", ["birthday", "floral", "designer"], "Two-tier cake bordered with pink buttercream roses"),
    "IMG_20261220_145639.jpg": ("Lilac two-tier cake", ["birthday", "designer"], "Two-tier lilac rosette cake"),
    "IMG_20261220_145654.jpg": ("Blue and white gold-board cake", ["birthday", "designer"], "Blue and white celebration cake on a gold board"),
    "IMG_20261220_145702.jpg": ("Black chocolate cake", ["birthday", "chocolate"], "Black chocolate cake with a rolled chocolate shard"),
    "IMG_20261220_145716.jpg": ("Cartoon birthday cake", ["birthday", "kids"], "Blue and white cartoon-themed birthday cake"),
    "IMG_20261220_145723.jpg": ("Orange floral cake", ["birthday", "floral"], "White cake with orange buttercream roses and a butterfly"),
    "IMG_20261220_145735.jpg": ("Black drip rosette cake", ["birthday", "chocolate", "designer"], "Black drip cake with white rosettes"),
    "IMG_20261220_145745.jpg": ("Sprinkle photo cake", ["photo-print", "birthday", "designer"], "Photo cake with a sprinkle border"),
    "IMG_20261220_145757.jpg": ("Spider-themed cake", ["birthday", "kids"], "White spider-themed birthday cake"),
    "IMG_20261220_145813.jpg": ("Loaf cakes", ["bakery"], "Sliced homemade loaf cakes packed to share"),
    "IMG_20261220_145853.jpg": ("Pink and white floral cake", ["birthday", "floral"], "Pink and white floral birthday cake"),
    "IMG_20261220_145907.jpg": ("Cherry ruffle cake", ["birthday"], "White ruffle cake finished with cherries"),
    "IMG_20261220_145918.jpg": ("Blush bow cake", ["birthday", "designer"], "Blush cake with a bow, pearls, and a name"),
    "IMG_20261220_145929.jpg": ("Cookies and cream cake", ["birthday", "chocolate"], "Cookies-and-cream birthday cake"),
    "IMG_20261220_145941.jpg": ("Butterfly birthday cake", ["birthday", "designer"], "White birthday cake ringed with blue butterflies"),
    "IMG_20261220_145949.jpg": ("Two-tier kids formal cake", ["birthday", "kids", "designer"], "Two-tier black, white, and blue kids cake"),
    "IMG_20261220_150049.jpg": ("Cream pastry boxes", ["bakery"], "Individual cream pastries packed in boxes"),
    "IMG_20261220_150057.jpg": ("Heart rosette cake", ["birthday", "designer"], "Heart-shaped rosette cake with a caramel drip"),
    "IMG_20261220_150116.jpg": ("Yellow rose cake", ["floral", "designer"], "Yellow celebration cake with roses and a gold heart"),
    "IMG_20261220_150128.jpg": ("Car-shaped cake", ["birthday", "kids", "designer"], "Car-shaped blue birthday cake"),
    "IMG_20261220_150201.jpg": ("Pink and blue butterfly cake", ["birthday", "designer"], "Butterfly cake in pink and blue buttercream"),
    "IMG_20261220_150237.jpg": ("Baby blue two-tier cake", ["birthday", "kids", "designer"], "Two-tier baby blue celebration cake"),
    "IMG_20261220_150318.jpg": ("Floral cake for Papa", ["birthday", "occasion", "floral"], "Yellow floral cake made for Papa"),
    "IMG_20261220_150329.jpg": ("Floral cake for Mom", ["occasion", "floral"], "White cake with purple flowers made for Mom"),
    "IMG_20261220_150341.jpg": ("New Year cake", ["occasion"], "White New Year celebration cake"),
    "IMG_20261220_150350.jpg": ("Yellow drip rosette cake", ["birthday", "designer"], "Yellow drip cake with white rosettes"),
    "IMG_20261220_150359.jpg": ("Rainbow number cake", ["birthday", "kids", "designer"], "Rainbow-centred number cake"),
    "IMG_20261220_150407.jpg": ("Christmas and New Year cake", ["occasion", "floral"], "Floral cake for Christmas and New Year"),
    "IMG_20261220_150443.jpg": ("Doll-themed birthday cake", ["birthday", "kids", "designer"], "Lilac doll-themed cake with butterflies"),
    "IMG_20261220_150455.jpg": ("Family photo cake", ["photo-print", "occasion", "designer"], "Photo cake made for a family celebration"),
    "IMG_20261220_150506.jpg": ("Fitness theme cake", ["birthday", "designer"], "White theme cake with a fitness topper"),
    "IMG_20261220_150519.jpg": ("Two-tier doll cake", ["birthday", "kids", "designer"], "Two-tier doll cake in peach and white"),
    "IMG_20261220_150601.jpg": ("Two-tier superhero cake", ["birthday", "kids"], "Two-tier blue superhero birthday cake"),
    "IMG_20261220_150654.jpg": ("Couple anniversary cake", ["anniversary", "designer"], "Lilac anniversary cake with a couple illustration"),
    "IMG_20261220_150707.jpg": ("Rose cake with a number", ["anniversary", "floral"], "White rose cake marking a numbered celebration"),
    "IMG_20261220_150734.jpg": ("Glazed mini cakes", ["bakery"], "Glazed mini cakes with initials"),
    "IMG_20261220_150815.jpg": ("Anniversary note cake", ["anniversary"], "White anniversary cake with a note-card topper"),
    "IMG_20261220_150825.jpg": ("Starry blue cake", ["birthday"], "Blue and white cake with stars and balloons"),
    "IMG_20261220_150836.jpg": ("Cake for Mama and Mami", ["occasion", "designer"], "Red and gold cake made for Mama and Mami"),
    "IMG_20261220_150846.jpg": ("Fairy and butterfly cake", ["birthday", "kids", "designer"], "Yellow fairy cake surrounded by butterflies"),
    "IMG_20261220_150856.jpg": ("Unicorn birthday cake", ["birthday", "kids"], "Pink unicorn birthday cake"),
    "IMG_20261220_150937.jpg": ("White fairy cake", ["birthday", "kids", "designer"], "White fairy cake with an umbrella topper"),
    "IMG_20261220_150952.jpg": ("Butterfly frame cake", ["birthday", "designer"], "Square-framed cake edged with blue butterflies"),
    "IMG_20261220_151003.jpg": ("Yellow bow cake", ["birthday", "designer"], "White cake with a yellow bow and butterflies"),
    "IMG_20261220_151017.jpg": ("Butterfly garden cake", ["birthday", "kids", "designer"], "White and blush birthday cake with a butterfly garden topper"),
    "IMG_20261220_151027.jpg": ("Starry fairy cake", ["birthday", "kids"], "White starry cake with a seated fairy topper"),
    "IMG_20261220_151038.jpg": ("Heart anniversary cake", ["anniversary", "designer"], "White anniversary cake topped with a large red heart"),
    "IMG_20261220_151051.jpg": ("Calendar anniversary cake", ["anniversary", "floral", "designer"], "Anniversary cake with a calendar plaque and red roses"),
    "IMG_20261220_151102.jpg": ("Fairy and shoe cake", ["birthday", "kids", "designer"], "Pink birthday cake with a fairy and a shoe topper"),
    "IMG_20261220_151120.jpg": ("Chocolate office-theme cake", ["birthday", "chocolate", "designer"], "Dark chocolate cake with an office-theme topper"),
    "IMG_20261220_151132.jpg": ("Profession theme cake", ["birthday", "designer", "occasion"], "White and red profession-themed celebration cake"),
    "IMG_20261220_151140.jpg": ("Rose birthday cake", ["birthday", "floral"], "White birthday cake with red roses and a gold heart"),
    "IMG_20261220_151149.jpg": ("Photo butterfly cake", ["photo-print", "birthday", "designer"], "Photo birthday cake framed with butterflies"),
    "IMG_20261220_151232.jpg": ("Teachers’ Day cake", ["occasion"], "Colourful cake made for Teachers’ Day"),
    "IMG_20261220_151310.jpg": ("Second birthday cake", ["birthday", "kids", "designer"], "Two-tier butterfly cake for a second birthday"),
    "IMG_20261220_151345.jpg": ("Pink cat-topper cake", ["birthday", "kids"], "Pink kids cake with a cat topper"),
    "IMG_20261220_151403.jpg": ("Ruffle photo cake", ["photo-print", "birthday", "designer"], "Tall ruffle cake with a photo topper"),
    "IMG_20261220_151415.jpg": ("Teddy bear tier cake", ["birthday", "kids", "designer"], "Two-tier blue cake covered with teddy bears"),
    "IMG_20261220_151457.jpg": ("Panda cake", ["birthday", "kids"], "White celebration cake with a panda topper"),
    "IMG_20261220_151533.jpg": ("Square ruffle photo cake", ["photo-print", "birthday", "kids", "designer"], "Square ruffle cake with a printed topper"),
    "IMG_20261220_151558.jpg": ("White and gold drip cake", ["anniversary", "designer", "floral"], "White and gold drip cake with roses"),
    "IMG_20261220_151617.jpg": ("Cricket theme cake", ["birthday", "kids", "designer"], "Two-tier cricket-themed birthday cake"),
    "IMG_20261220_151632.jpg": ("Tuxedo cake", ["birthday", "designer"], "Tuxedo-styled cake with a car topper"),
    "IMG_20261220_151649.jpg": ("Floral arch anniversary cake", ["anniversary", "floral", "designer"], "Pink anniversary cake under a floral arch"),
    "IMG_20261220_151704.jpg": ("Brownie window box", ["bakery", "brownie"], "Brownie slab packed in a window box"),
    "IMG_20261220_151721.jpg": ("Number four vehicle cake", ["birthday", "kids"], "Vehicle-themed cake for a fourth birthday"),
    "IMG_20261220_151812.jpg": ("Fairy birthday cake", ["birthday", "kids", "designer"], "White fairy birthday cake with butterflies"),
    "IMG_20261220_151829.jpg": ("Sixtieth chocolate cake", ["birthday", "chocolate"], "Chocolate shard cake for a 60th birthday"),
    "IMG_20261220_151858.jpg": ("Gold 60th birthday cake", ["birthday", "designer"], "Two-tier white and gold cake for a 60th birthday"),
    "IMG_20261220_151927.jpg": ("Classic anniversary cake", ["anniversary"], "Classic white anniversary cake with a script topper"),
    "IMG_20261220_151946.jpg": ("Fairy-topped birthday cake", ["birthday", "kids"], "White birthday cake with a fairy topper and butterflies"),
    "IMG_20261220_152036.jpg": ("White and gold rose cake", ["birthday", "floral", "designer"], "White and gold cake with red roses"),
    "IMG_20261220_152050.jpg": ("Textured pink heart cake", ["birthday", "designer"], "Textured pink cake with gold hearts"),
    "IMG_20261220_152139.jpg": ("Heart-shaped calendar cake", ["anniversary", "designer"], "Heart-shaped cake with a calendar and roses"),
    "IMG_20261220_152201.jpg": ("Flower-topped birthday cake", ["birthday", "floral"], "Tall white birthday cake topped with small flowers"),
    "IMG_20261220_152221.jpg": ("New Year birthday cake", ["birthday", "occasion"], "Pink New Year birthday cake with sprinkles"),
    "IMG_20261220_152237.jpg": ("Star sprinkle cake", ["birthday", "kids"], "White sprinkle cake topped with stars"),
    "IMG_20261220_152348.jpg": ("Lilac butterfly cake", ["birthday", "designer"], "Lilac celebration cake seen from the side, with butterflies"),
    "IMG_20261220_152518.jpg": ("Yellow character face cake", ["birthday", "kids", "designer"], "Round character-face cake piped in yellow and blue"),
}


def save_jpeg(im: Image.Image, dest: Path, max_edge: int, quality: int) -> tuple[int, int]:
    copy = im.copy()
    copy.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    copy.save(dest, "JPEG", quality=quality, optimize=True, progressive=True)
    return copy.size


def main() -> None:
    items = []
    categories = []
    folders = sorted(
        (
            folder
            for folder in ROOT.iterdir()
            if folder.is_dir()
            and folder.name.casefold() not in NON_CATEGORY_DIRS
        ),
        key=lambda folder: folder.name.casefold(),
    )

    category_sources = []
    for folder in folders:
        sources = sorted(
            (
                path
                for path in folder.rglob("*")
                if path.is_file() and path.suffix.casefold() in IMAGE_EXTENSIONS
            ),
            key=lambda path: path.relative_to(folder).as_posix().casefold(),
        )
        if sources:
            category_sources.append((folder, sources))

    if not category_sources:
        raise RuntimeError("No supported cake photos found inside category folders.")

    for output_dir in (OUT_SM, OUT_LG):
        if output_dir.exists():
            for old_image in output_dir.iterdir():
                if old_image.is_file() and old_image.suffix.casefold() == ".jpg":
                    old_image.unlink()

    for folder, sources in category_sources:
        folder_label = CATEGORY_LABELS.get(folder.name.casefold(), folder.name)
        category_id = re.sub(r"[^a-z0-9]+", "-", folder_label.casefold()).strip("-")
        featured = None

        for index, src in enumerate(sources, start=1):
            with Image.open(src) as raw:
                im = ImageOps.exif_transpose(raw).convert("RGB")
            output_name = f"{category_id}-{index:03d}.jpg"
            lg_w, lg_h = save_jpeg(im, OUT_LG / output_name, 1400, 74)
            save_jpeg(im, OUT_SM / output_name, 760, 70)

            title, _, alt = META.get(
                src.name,
                (
                    f"{folder_label} photo {index}",
                    [],
                    f"{folder_label} made by Bhavi Cakes",
                ),
            )
            item = {
                "file": output_name,
                "source": src.relative_to(ROOT).as_posix(),
                "title": title,
                "alt": alt,
                "tags": [category_id],
                "w": lg_w,
                "h": lg_h,
            }
            items.append(item)
            if featured is None:
                featured = item
            print(f"{folder_label}: {src.name} {lg_w}x{lg_h}")

        categories.append(
            {
                "id": category_id,
                "label": folder_label,
                "count": len(sources),
                "image": featured["file"],
                "alt": featured["alt"],
            }
        )

    GALLERY_JS.parent.mkdir(parents=True, exist_ok=True)
    GALLERY_JS.write_text(
        "// Generated by scripts/optimize_photos.py — re-run `npm run photos` after adding images.\n"
        "export const categories = "
        + json.dumps(categories, indent=2, ensure_ascii=False)
        + ";\n\nexport const photos = "
        + json.dumps(items, indent=2)
        + ";\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(categories)} categories and {len(items)} photos to {GALLERY_JS}")


if __name__ == "__main__":
    main()
