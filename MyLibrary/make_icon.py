from PIL import Image, ImageDraw

SIZE = 512
NAVY = (7, 22, 43, 255)
NAVY_MID = (15, 42, 69, 255)
GOLD = (224, 177, 82, 255)
GOLD_DARK = (155, 103, 37, 255)
CREAM = (250, 241, 216, 255)

im = Image.new("RGBA", (SIZE, SIZE), NAVY)
d = ImageDraw.Draw(im)
d.rounded_rectangle((12, 12, 500, 500), radius=104, fill=NAVY_MID, outline=GOLD, width=11)
d.rounded_rectangle((29, 29, 483, 483), radius=88, outline=(76, 100, 122, 255), width=3)

# House, golden roof, and illuminated window.
d.polygon([(76, 231), (256, 83), (436, 231), (405, 231), (405, 408), (107, 408), (107, 231)],
          fill=(10, 31, 53, 255), outline=GOLD)
d.line([(76, 231), (256, 83), (436, 231)], fill=GOLD, width=17)
d.line([(107, 231), (107, 408), (405, 408), (405, 231)], fill=GOLD_DARK, width=7)

# Bookshelf.
d.rectangle((132, 244, 205, 339), fill=(20, 48, 71, 255), outline=GOLD, width=4)
for x, top, color in [(143, 257, (176, 92, 48, 255)), (161, 250, (214, 169, 82, 255)),
                      (179, 263, (74, 112, 132, 255))]:
    d.rounded_rectangle((x, top, x + 13, 328), radius=3, fill=color, outline=CREAM, width=2)
d.line([(137, 333), (200, 333)], fill=GOLD, width=4)

# Warm window.
d.rectangle((291, 249, 367, 326), fill=(237, 191, 95, 255), outline=GOLD, width=5)
d.line([(329, 252), (329, 323)], fill=(112, 76, 39, 255), width=5)
d.line([(294, 287), (364, 287)], fill=(112, 76, 39, 255), width=5)

# Open ivory book.
d.polygon([(93, 355), (244, 382), (250, 455), (108, 431)], fill=CREAM, outline=GOLD)
d.polygon([(419, 355), (268, 382), (262, 455), (404, 431)], fill=CREAM, outline=GOLD)
d.line([(256, 382), (256, 457)], fill=GOLD, width=8)
for y in (390, 406, 422):
    d.line([(124, y), (224, y + 15)], fill=(181, 145, 88, 255), width=4)
    d.line([(288, y + 15), (388, y)], fill=(181, 145, 88, 255), width=4)

for x, y, r in [(93, 112, 6), (415, 111, 6), (438, 362, 5)]:
    d.ellipse((x-r, y-r, x+r, y+r), fill=GOLD)

im.save("homelib_logo.png")
im.save("icon.ico", format="ICO", sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])
print("Created HomeLib icon: homelib_logo.png and icon.ico")
