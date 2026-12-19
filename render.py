from pathlib import Path
import subprocess, wave, struct
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
W,H=1080,1920
INK='#0E1724'; BLUE='#29B2FE'; ORANGE='#F57207'; PALE='#E8F6FF'; WHITE='#FFFFFF'
FONT=ROOT/'fonts/Roboto.ttf'
def font(size): return ImageFont.truetype(str(FONT),size)
def text(d,xy,s,size=48,fill=INK): d.text(xy,s,font=font(size),fill=fill,stroke_width=0)
def rounded(d,box,fill,r=30,outline=None,width=1): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def center(d,y,s,size=68,fill=INK):
    f=font(size); b=d.textbbox((0,0),s,font=f); d.text(((W-(b[2]-b[0]))/2,y),s,font=f,fill=fill)
def scene(i,clean=False,branded_clean=False):
    im=Image.new('RGB',(W,H),WHITE); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,287),fill=INK); d.rectangle((0,1633,W,H),fill=INK)
    d.ellipse((-150,300,180,630),fill=PALE); d.ellipse((900,1300,1190,1590),fill=PALE)
    if i==5:
        if not clean or branded_clean:
            logo=Image.open(ROOT/'media-kit/FLN LOGO - WEB/FLN_LOGO_WEB.png').convert('RGBA')
            logo.thumbnail((780,250)); im.paste(logo,((W-logo.width)//2,790),logo); d=ImageDraw.Draw(im)
            center(d,1100,'freelancer.com',64)
        return im
    titles=[('YOUR AI CAN HIRE','REAL PEOPLE.'),('ASK IN CHAT.','FIND THE RIGHT PRO.'),('ONE THREAD.','REAL PROGRESS.'),('YOUR MONEY.','YOUR APPROVAL.'),('HIRE SMARTER.','STAY IN CONTROL.')]
    if not clean:
        center(d,390,titles[i][0],63); center(d,475,titles[i][1],72,BLUE if i!=3 else ORANGE)
    rounded(d,(100,650,980,1350),'#F3F8FB',42)
    if i==0:
        rounded(d,(150,720,930,1250),WHITE,32)
        rounded(d,(200,790,840,950),PALE,24)
        if not clean: text(d,(230,815),'Hire someone to fix my',39); text(d,(230,870),'checkout bug.',39)
        rounded(d,(640,1050,860,1130),BLUE,24)
        if not clean: text(d,(690,1065),'SEND',38,WHITE)
    elif i==1:
        for j in range(3):
            y=720+j*175; rounded(d,(155,y,925,y+145),WHITE,24); d.ellipse((190,y+28,280,y+118),fill=BLUE)
            rounded(d,(315,y+35,780,y+55),'#B7CFDD',10); rounded(d,(315,y+83,690,y+100),'#DCEAF1',8)
        if not clean: center(d,1380,'POSTS JOBS & FINDS FREELANCERS',32)
    elif i==2:
        for j in range(3):
            y=735+j*150; rounded(d,(165+(j%2)*140,y,800+(j%2)*50,y+112),BLUE if j==1 else WHITE,24)
        if not clean: center(d,1380,'MESSAGES AND MILESTONES',38)
    elif i==3:
        rounded(d,(180,735,900,1240),WHITE,32)
        d.ellipse((455,790,625,960),fill=PALE); d.line((490,875,525,910,595,840),fill=BLUE,width=15)
        rounded(d,(290,1050,790,1160),ORANGE,22)
        if not clean: text(d,(375,1075),'APPROVE',48,WHITE); center(d,1380,'YOU APPROVE EVERY PAYMENT',39)
    else:
        d.ellipse((390,795,690,1095),fill=BLUE); d.line((465,945,520,1000,625,880),fill=WHITE,width=22)
    return im

def build(clean, branded_clean=False):
    target=ROOT/('entry_clean_branded.mp4' if branded_clean else 'entry_clean.mp4' if clean else 'entry_final.mp4')
    folder=ROOT/('frames_clean_branded' if branded_clean else 'frames_clean' if clean else 'frames'); folder.mkdir(exist_ok=True)
    durations=[2,6,7,7,2,2]
    for i in range(6): scene(i,clean,branded_clean).save(folder/f'{i}.png')
    args=[imageio_ffmpeg.get_ffmpeg_exe(),'-y']
    for i,seconds in enumerate(durations): args += ['-loop','1','-framerate','30','-t',str(seconds),'-i',str(folder/f'{i}.png')]
    args += ['-i',str(ROOT/'audio/play-techno-original.mp3')]
    graph=''.join(f"[{i}:v]zoompan=z='min(zoom+0.00015,1.035)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1,format=yuv420p[v{i}];" for i in range(6))+''.join(f'[v{i}]' for i in range(6))+'concat=n=6:v=1:a=0[v];[6:a]atrim=duration=26,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.3,afade=t=out:st=25:d=1,volume=0.6[a]'
    args += ['-filter_complex',graph,'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-movflags','+faststart','-shortest',str(target)]
    subprocess.run(args,check=True)
if __name__=='__main__':
    build(False); build(True); build(True,True)
