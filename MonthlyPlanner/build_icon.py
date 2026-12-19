from PIL import Image, ImageDraw, ImageFont
import os
os.makedirs("assets", exist_ok=True)
S=512
im=Image.new("RGBA",(S,S),(12,30,54,255))
d=ImageDraw.Draw(im)
d.rounded_rectangle((10,10,502,502),radius=96,fill=(16,47,82),outline=(218,181,103),width=12)
# subtle inner frame
d.rounded_rectangle((27,27,485,485),radius=78,outline=(245,218,157),width=3)
# calendar body
d.rounded_rectangle((65,92,370,397),radius=25,fill=(249,243,226),outline=(214,177,99),width=9)
d.rounded_rectangle((65,92,370,174),radius=22,fill=(24,55,91))
d.rectangle((65,145,370,174),fill=(24,55,91))
# spiral rings
for x in (125,205,285):
    d.arc((x-19,54,x+19,132),180,360,fill=(238,196,104),width=13)
    d.line((x-19,93,x-19,117),fill=(238,196,104),width=11)
    d.line((x+19,93,x+19,117),fill=(238,196,104),width=11)
try:
    f=ImageFont.truetype("arial.ttf",25)
    fb=ImageFont.truetype("arialbd.ttf",30)
    fs=ImageFont.truetype("arialbd.ttf",54)
except:
    f=fb=fs=ImageFont.load_default()
d.text((217,121),"MONTHLY",font=f,fill=(255,248,229),anchor="mm")
# calendar grid
for y in (226,278,330):
    d.line((88,y,347,y),fill=(199,187,164),width=3)
for x in (152,216,280):
    d.line((x,188,x,365),fill=(199,187,164),width=3)
d.rounded_rectangle((154,280,214,328),radius=8,fill=(218,177,82))
d.text((184,304),"15",font=fb,fill=(20,42,66),anchor="mm")
# word tile
d.rounded_rectangle((300,264,478,430),radius=25,fill=(26,103,190),outline=(255,255,255),width=7)
d.text((388,342),"W",font=ImageFont.truetype("arialbd.ttf",92) if os.path.exists("C:/Windows/Fonts/arialbd.ttf") else fb,fill="white",anchor="mm")
# PDF tag
d.rounded_rectangle((327,380,480,477),radius=18,fill=(195,43,52),outline="white",width=6)
d.text((403,427),"PDF",font=fb,fill="white",anchor="mm")
# gold flourish bottom left
d.arc((35,380,178,495),190,330,fill=(231,194,112),width=8)
d.ellipse((68,431,84,447),fill=(231,194,112))
im.save("assets/monthlyplanner_icon.png")
im.save("assets/monthlyplanner_icon.ico",format="ICO",sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
