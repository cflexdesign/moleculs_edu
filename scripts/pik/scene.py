"""Original, vector-drawn timing chart for the lesson. No imported artwork or AI model."""
import io,math,subprocess,sys
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import pypdfium2 as pdf
from math import sin,cos,pi
for name,font in [('bold','Trebuchet MS Bold'),('reg','Trebuchet MS')]:
 fm.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/'+font+'.ttf'))
out=Path('outputs/assets/studio')
out.mkdir(exist_ok=True,parents=True)
dark='#342635';milk='#FFF4D9';ink='#29203B';blue='#264EB5';rust='#D43E2D';gold='#FFB617';sun='#FFD367';bg='#FEE6B8';green='#045753'
def color(c):
 d.setFillColor(HexColor(c))
def start(w=1280,h=720):
 global stream,d
 stream=io.BytesIO();d=Canvas(stream,pagesize=(w,h),invariant=1);d.translate(0,h);d.scale(1,-1)
def end(name='',scale=1):
 d.showPage();d.save()
 buf=pdf.PdfDocument(stream.getvalue());pg=buf[0];im=pg.render(scale=scale).to_pil()
 if name:im.save(out/(name+'.jpg'),quality=94,subsampling=0)
 data=im.tobytes();pg.close();buf.close()
 return data
def shape(c,*points):
 color(c);q=d.beginPath()
 for i,p in enumerate(points):
  if len(p)==2:(q.lineTo if i else q.moveTo)(*p)
  else:q.curveTo(*p)
 q.close();d.drawPath(q,stroke=0,fill=1)
def ell(x,y,w,h,c):
 color(c);d.ellipse(x-w,y-h,x+w,y+h,fill=1,stroke=0)
def rect(x,y,w,h,c,r=0):
 color(c);d.roundRect(x,y,w,h,r,fill=1,stroke=0)
def line(x,y,a,b,c,w=4):
 d.setLineCap(1);d.setStrokeColor(HexColor(c));d.setLineWidth(w);d.line(x,y,a,b)
def word(x,y,t,c,s=35,font='bold',align=False):
 d.saveState();d.translate(x,y);d.scale(1,-1);color(c);d.setFont(font,s)
 (d.drawCentredString if align else d.drawString)(0,0,t);d.restoreState()
def push(x,y,s=1,a=0):
 d.saveState();d.translate(x,y);d.scale(s,s);d.rotate(a)
pop=lambda:d.restoreState()
def star(x,y,r,c):
 shape(c,(x-r,y),(x-r*.23,y-r*.21),(x,y-r),(x+r*.23,y-r*.21),(x+r,y),(x+r*.23,y+r*.21),(x,y+r),(x-r*.23,y+r*.21))
def bake():
 rect(0,0,1280,720,bg)
 # Plaster arches and striped awning
 for x in (70,645,1212):
  ell(x,296,239,224,'#F5CF94');rect(x-239,296,478,348,'#F5CF94')
  ell(x,299,211,202,'#FFEFCC');rect(x-211,299,422,345,'#FFEFCC')
  rect(x-12,92,24,470,'#FBE3AD');rect(x-205,289,411,20,'#FBE3AD')
 for x in range(-1,13):
  a=x*112-8
  c=('#EA6748','#FFF2C9')[x%2]
  rect(a,0,112,38,c);ell(a+56,37,56,40,c)
 # sun patches
 shape('#FFF7DC',(219,93),(345,93),(137,579),(2,579))
 shape('#FFF7DC',(363,93),(413,93),(208,579),(158,579))
 # warm wood
 rect(0,566,1280,154,'#DE8152');rect(0,566,1280,80,'#F5A969');rect(0,636,1280,12,'#FDCC86')
 for x,y,l in [(345,607,112),(478,607,24),(875,592,125),(664,669,181),(282,683,76),(929,681,67)]:
  line(x,y,x+l,y,'#C76244',4)
 for x in [144,489,806,1163]:ell(x,683,6,6,'#A64539')
 # flour, bread basket
 push(74,400,1,-14)
 for x,rot in [(-58,-23),(43,-5),(106,26)]:
  push(x,0,1,rot)
  rect(-42,-166,84,299,'#BE5931',41);rect(-39,-166,69,292,'#EF9031',34)
  for j in [0,1,2]:shape('#FFE199',(-32,-98+j*50),(-33,-128+j*50,7,-141+j*50,23,-138+j*50),(20,-112+j*50,0,-103+j*50,-32,-98+j*50))
  pop()
 pop()
 rect(-48,433,300,160,green,25);rect(-56,425,323,31,'#167570',14)
 for x in range(12,254,30):line(x,476,x,534,'#2B8880',6)
 shape('#DC4B36',(1030,409),(1240,409),(1304,601),(1073,601))
 shape('#AC362C',(1240,409),(1324,409),(1324,601),(1304,601))
 line(1071,494,1261,494,'#F1764D',6)
 for i in (0,1,2):
  push(1096+83*i,388,1,(-17,7,18)[i]);ell(0,0,55,65,'#BE5B28');ell(-4,-8,50,58,'#E99037')
  for j in range(4):line(-32+j*15,-28,-24+j*15,14,'#FFD78A',7)
  pop()
 rect(1020,414,274,26,'#F2724E',10)
 for i in (0,1,2):star(1112+54*i,540,17,'#FFEDBD')
 for x,y in [(731,587),(752,594),(791,574),(274,580),(966,575)]:ell(x,y,5,3,'#AF5633')
def bell(rot=0):
 push(841,158,1,rot)
 line(0,-2,0,40,dark,12);ell(0,42,26,26,'#BB6226');ell(0,42,13,13,bg)
 ell(0,190,26,25,'#8B462B')
 shape('#E38717',(-106,179),(-61,126,-97,56,0,49),(92,54,62,134,106,179))
 shape('#FFBE1F',(-106,179),(-67,134,-97,58,0,49),(42,53,64,135,60,179))
 shape('#FFE78A',(-57,136),(-56,69,-17,70,-12,76),(-19,116,-42,142,-57,136))
 rect(-111,169,222,27,'#B95C20',13);rect(-111,165,205,21,'#FFCF38',10)
 rect(-83,147,165,8,'#D87916',4)
 pop()
 line(841,-10,841,150,green,12)
 for i in range(0,149,22):line(836,i+6,846,i,'#488072',3)
 ell(841,158,16,16,green)
def bird(x,y,lean=0,squash=1,wing=0,blink=False,bad=False):
 push(x,y)
 for dx in (-28,28):
  line(dx,-51*squash,dx-4,0,dark,10);line(dx-6,0,dx+20,0,dark,10)
 d.scale(1/math.sqrt(squash),squash);d.translate(0,-109);d.rotate(lean)
 push(-70,30,1,-wing*.12)
 shape(rust,(-129,-24),(29,0),(18,54))
 shape('#F7613B',(-129,-24),(16,12),(-32,20))
 pop()
 shape('#B65429',(-104,45),(-122,-36,-35,-106,27,-106),(101,-109,108,-41,114,-17),(136,111,-33,119,-104,45))
 shape('#DF7840',(-106,40),(-102,-22,-47,-105,27,-106),(80,-106,111,-69,114,-17),(69,62,-39,65,-106,40))
 shape(milk,(-60,62),(16,74,-9,-88,75,-80),(105,-69,110,-36,116,-14),(130,79,27,113,-60,62))
 shape('#9E462B',(-41,-86),(-90,-129),(-16,-94),(1,-98),(-39,-136),(28,-101))
 shape('#F39B0D',(98,-58),(161,-42),(102,-22))
 shape('#FFBB10',(98,-58),(161,-42),(101,-38))
 if not blink:
  ell(57,-48,20,23,dark);ell(63,-57,6,7,'#FFFFF8')
 else:line(43,-47,68,-50,dark,7)
 ell(68,-16,15,9,'#FF9561')
 push(-3,-6,1,wing)
 shape('#803A7F' if bad else '#19377F',(11,1),(-23,-52,-95,4,-150,29),(-91,81,-4,59,11,1))
 shape('#993F82' if bad else blue,(9,-1),(-23,-54,-99,4,-150,29),(-83,59,-16,40,9,-1))
 for j in range(3):line(-106+j*24,25-j*8,-95+j*24,22-j*8,'#729BF6',5)
 pop();pop()
def smooth(t):
 a=max(0,min(1,t));return a*a*(3-2*a)
def sample(t,wrong=False,empty=False):
 bake()
 leap=0;side=0;squash=1;lean=0;wing=0
 for a,b,h,distance in [(2.52,3.48,54,30),(5.45,6.95,95,82)]:
  squash-=.25*(smooth((t-a+.4)/.29)-smooth((t-a+.11)/.11))
  squash-=.18*(smooth((t-b)/.09)-smooth((t-b-.09)/.24))
  if a<=t<=b:
   u=(t-a)/(b-a);leap=4*u*(1-u)*h;side=distance*sin(pi*u)*(1-.87*smooth((u-.5)/.24));wing=sin(pi*u)*52
 lean=-14*(smooth((t-.3)/.55)-smooth((t-1.8)/.32))+9*(smooth((t-3.56)/.25)-smooth((t-4.25)/.42))
 lean-=10*(smooth((t-7.35)/.45))
 swing=0
 stamp=6.2 if not wrong else 2.95
 if t>stamp:
  a=t-stamp;swing=-27*sin(a*8)*math.exp(-a*1.6)
 bell(swing)
 if not empty:
  ell(489+side,575,140-leap*.33,16-leap*.046,'#D77E52')
  bird(489+side,569-leap,lean,squash,wing,any(a<t<a+.11 for a in [1.1,3.55,4.62,7.02,8.3]),wrong)
 if stamp<t<stamp+.6:
  r=sin((t-stamp)*pi/.6)
  for x,y,w in [(699,223,30),(1008,246,23),(747,388,14),(971,350,17)]:star(x,y,w*r,'#FC7920')
 if t>7.35:
  for x,y,w in [(318,293,23),(561,261,14),(419,237,17)]:star(x,y,w*smooth((t-7.35)*4),'#EF742D')
if __name__=='__main__':
 for name,t in [('start',.05),('look',1.5),('miss',3),('ready',5.3),('hit',6.2),('ring',6.42),('end',8.5),('empty',0),('error',3.19)]:
  start();sample(t,name=='error',name=='empty');end(name)
 if 'render' in sys.argv:
  ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-video_size','1280x720','-pix_fmt','rgb24','-framerate','24','-i','-','-an','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'pik.mp4')],stdin=subprocess.PIPE)
  for f in range(216):
   start();sample(f/24);ff.stdin.write(end())
  ff.stdin.close();assert not ff.wait()
