import scene as c
from scene import *
def pane(name,x,y,w,h):
 d=c.d;d.saveState();p=d.beginPath();p.roundRect(x,y,w,h,16);d.clipPath(p,stroke=0)
 push(x,y,w/1280)
 sample({'start':0,'look':1.5,'miss':3,'error':3.19,'ready':5.3,'hit':6.2,'ring':6.42,'end':8.5}[name],name=='error')
 pop();pop()
def pair(name,key1,key2,left,right,head):
 start(1280,545);rect(0,0,1280,545,'#FFF6E3')
 word(30,75,head,dark,49)
 for i,(key,t) in enumerate([(key1,left),(key2,right)]):
  x=28+624*i;pane(key,x,109,601,338);word(x,505,t,green,36)
 end(name)
pair('duo','miss','hit','А     Первый прыжок','Б     Второй прыжок','На каком кадре пора дать звон?')
pair('find','error','miss','А','Б','Найдите две ошибки в одном кадре')
pair('prep','ready','hit','5,3 с     Толчок','6,2 с     Касание','Зачем Пик присел перед прыжком')
pair('hold','hit','end','Сразу после удара','После короткой паузы','Где закончить сцену')
pair('compare','start','look','Смотрит перед собой','Поднял голову','Куда смотрит Пик')
pair('impact','hit','ring','6,2 с     Клюв коснулся края','6,4 с     Колокольчик качнулся','Удар и его следствие')
def row(keys,notes,title,name):
 start(1440,465);rect(0,0,1440,465,'#FEF4DE');word(34,77,title,dark,54)
 for i,(k,s) in enumerate(zip(keys,notes)):
  x=30+i*466;pane(k,x,114,447,251);word(x,426,s,green,32)
 end(name)
row(['look','miss','ring'],['0–2 с    Увидел','2–5 с    Не достал','5–9 с    Получилось!'],'Пекарня открывается','board')
row(['hit','look','miss'],['А','Б','В'],'Как расставить кадры?','shuffle')
row(['miss','ready','ring'],['Короткий прыжок','Пауза и приседание','Касание и звон'],'Две попытки за девять секунд','timing')
start(1280,590);rect(0,0,1280,590,'#FFF6E3')
word(53,84,'Пик',dark,60);word(176,81,'/   Лист персонажа',green,40,'reg')
ell(344,334,201,201,'#F9E5BA')
bird(354,492,0,1,0)
for i,(c1,desc) in enumerate([(rust,'Красный хвост'),(blue,'Синее крыло'),(gold,'Жёлтый клюв')]):
 y=202+i*107;rect(635,y-36,59,59,c1,13);word(724,y+8,desc,dark,42)
end('person')
start(1280,520);rect(0,0,1280,520,'#FBF1DE')
word(42,79,'Когда слышен колокольчик',dark,53)
for x,s,w in [(50,'Взгляд',260),(310,'Промах',390),(700,'Второй прыжок',520)]:
 rect(x,162,w-9,100,green,12);word(x+18,225,s,milk,36)
for t in range(10):
 x=50+130*t;line(x,273,x,298,ink,4);word(x,342,str(t),dark,32,'reg',True)
x=50+130*6.2;line(x,137,x,397,rust,8);ell(x,376,12,12,rust)
word(52,457,'До касания тихо',green,39);word(790,457,'6,2 с   ·   один звон',rust,39)
end('cue')
start(1280,530);rect(0,0,1280,530,'#FBF1DE')
word(49,78,'Как Пик отрывается от стойки',dark,52)
for i,(height,squash,wing,desc) in enumerate([(0,.77,0,'Присел'),(82,1,48,'Оттолкнулся'),(0,.91,0,'Приземлился')]):
 x=237+414*i;ell(x,390,134-height*.45,14,'#EBCDA1');bird(x,382-height,0,squash,wing)
 word(x,480,desc,green,36,'bold',True)
end('jump')
