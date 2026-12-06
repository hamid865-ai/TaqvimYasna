from PIL import Image, ImageDraw
from pathlib import Path

SIZE = 512
im = Image.new("RGBA", (SIZE, SIZE), (7, 20, 43, 255))
d = ImageDraw.Draw(im)
d.rounded_rectangle((14, 14, 498, 498), radius=104, fill=(8, 27, 57, 255), outline=(207, 157, 65, 255), width=12)
d.rounded_rectangle((31, 31, 481, 481), radius=88, outline=(46, 79, 119, 255), width=4)
gold, cream = (226, 177, 82, 255), (250, 239, 207, 255)
d.polygon([(76,158),(235,181),(250,375),(95,348)], fill=(116,69,25,255), outline=gold)
d.polygon([(436,158),(277,181),(262,375),(417,348)], fill=(116,69,25,255), outline=gold)
d.polygon([(91,137),(244,166),(250,355),(107,326)], fill=cream, outline=gold)
d.polygon([(421,137),(268,166),(262,355),(405,326)], fill=cream, outline=gold)
for i in range(5):
    y=198+i*27
    d.line([(125,y),(224,y+17)], fill=(184,145,83,255), width=5)
    d.line([(288,y+17),(387,y)], fill=(184,145,83,255), width=5)
d.line([(256,169),(256,376)], fill=gold, width=9)
d.polygon([(276,350),(313,357),(313,425),(295,411),(276,425)], fill=(194,129,43,255), outline=gold)
for x,y,r in [(106,92,7),(400,91,6),(420,400,5)]:
    d.ellipse((x-r,y-r,x+r,y+r), fill=gold)
im.save("icon.ico", format="ICO", sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])
im.resize((164,164), Image.Resampling.LANCZOS).save("setup_logo.png")
print("Created icon.ico and setup_logo.png")
