"""Render the fixed v0.2 demo as a silent, vertical 2D cartoon MP4."""
import argparse
import json
import math
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

W, H, FPS = 480, 854, 24
DURATION = 30

def robot(d, x, y, color, round_head, phase):
    x, y = int(x), int(y)
    bob = int(3 * math.sin(phase))
    y += bob
    d.ellipse((x-38, y+108, x+38, y+120), fill="#c1a9a1")
    for dx in (-19, 19):
        d.rounded_rectangle((x+dx-12, y+82, x+dx+12, y+110), 5, fill="#334155")
    d.rounded_rectangle((x-30, y+39, x+30, y+89), 12, fill=color, outline="#26364b", width=3)
    for dx in (-38, 38):
        d.rounded_rectangle((x+dx-8, y+46, x+dx+8, y+78), 7, fill=color, outline="#26364b", width=2)
    if round_head:
        d.ellipse((x-37, y-24, x+37, y+50), fill=color, outline="#26364b", width=3)
        d.ellipse((x-20, y-8, x+20, y+32), fill="#173e45")
        d.ellipse((x-12, y, x+12, y+24), fill="#fbbf24")
        d.ellipse((x-4, y+5, x+4, y+15), fill="#27272a")
    else:
        d.rounded_rectangle((x-40, y-16, x+40, y+48), 12, fill=color, outline="#26364b", width=3)
        d.rounded_rectangle((x-31, y-5, x+31, y+29), 8, fill="#172554")
        for dx in (-15, 15):
            d.ellipse((x+dx-7, y+5, x+dx+7, y+19), fill="#67e8f9")
        d.line((x, y-16, x, y-33), fill="#334155", width=4)
        d.ellipse((x-5, y-38, x+5, y-28), fill="#f97316")
    d.ellipse((x-8, y+55, x+8, y+71), fill="#fff7ed")

def wheel(d, x, y, t):
    x, y = int(x), int(y)
    d.ellipse((x-19,y-19,x+19,y+19),fill="#26364b",outline="#0f172a",width=2)
    d.ellipse((x-12,y-12,x+12,y+12),fill="#94a3b8")
    for i in range(3):
        a = t * 5 + i * math.pi * 2 / 3
        d.line((x,y,x+int(11*math.cos(a)),y+int(11*math.sin(a))),fill="#334155",width=2)
    d.ellipse((x-4,y-4,x+4,y+4),fill="#f1f5f9")

def frame(t):
    im = Image.new("RGB", (W,H), "#d7eff4")
    d = ImageDraw.Draw(im)
    d.ellipse((320,90,408,178),fill="#fff3bd")
    for x,y in [(20,160),(175,105),(310,210)]:
        d.ellipse((x,y,x+112,y+36),fill="#f7fcff")
        d.ellipse((x+25,y-14,x+78,y+39),fill="#f7fcff")
    d.rectangle((0,440,W,H),fill="#ead8c2")
    d.rectangle((0,445,W,460),fill="#b9d7c0")
    for x in range(0,W,80):
        d.line((x,460,x-55,H),fill="#dfc8b0",width=2)
    for y in (530,645,785):
        d.line((0,y,W,y),fill="#dfc8b0",width=2)
    d.ellipse((330,625,465,690),fill="#86c6da")
    d.ellipse((351,638,448,677),outline="#b9e8f1",width=3)
    # Four fixed storyboard beats; coordinates interpolate continuously.
    if t < 5:
        u=t/5; bx=115+35*u; px=275; wx=180+15*u; wy=620
    elif t < 13:
        u=(t-5)/8; bx=150+80*u; px=275+45*u; wx=195+175*u; wy=620+12*u
    elif t < 23:
        u=(t-13)/10; bx=230+40*u; px=320+60*u; wx=370-40*u; wy=632-45*math.sin(math.pi*u)
        d.polygon([(290,640),(350,640),(350,609)],fill="#b48b65",outline="#795a45")
        d.rounded_rectangle((302,596,361,641),8,outline="#946a44",width=4)
    else:
        u=(t-23)/7; bx=270-100*u; px=380-95*u; wx=330-135*min(1,u*1.8); wy=632-12*min(1,u*1.8)
        if u > .6:
            for i in range(6):
                a=i*math.pi/3+t
                x=235+90*math.cos(a); y=455+35*math.sin(a)
                d.ellipse((x-4,y-4,x+4,y+4),fill="#f59e0b")
    d.rounded_rectangle((45,567,185,606),9,fill="#a78bfa",outline="#514477",width=3)
    d.line((58,567,43,540),fill="#514477",width=5)
    wheel(d,75,620,t)
    robot(d,bx,505,"#fb923c",False,t*6)
    robot(d,px,505,"#2dd4bf",True,t*6+1)
    wheel(d,wx,wy,t)
    return im

def render(output, duration=DURATION, fps=FPS):
    if not 0 < duration <= DURATION or not 1 <= fps <= 60:
        raise ValueError("Invalid duration or fps")
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is required")
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    cmd=[ffmpeg,"-hide_banner","-loglevel","error","-y","-f","rawvideo",
         "-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","pipe:0",
         "-an","-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p",
         "-movflags","+faststart",str(output)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as process:
        try:
            for n in range(round(duration*fps)):
                process.stdin.write(frame(n/fps).tobytes())
        finally:
            process.stdin.close()
        if process.wait() != 0:
            raise RuntimeError("FFmpeg render failed")
    return output

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",default="output/demo.mp4")
    parser.add_argument("--duration",type=float,default=DURATION)
    args=parser.parse_args()
    print(render(args.output,args.duration))

if __name__=="__main__":
    main()
