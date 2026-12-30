from pathlib import Path
from reportlab.graphics.barcode import qrencoder
ROOT=Path(__file__).resolve().parent
RESULTS=ROOT.parent/'runoff-benchmark/results'
FLOOD_EVENT='15008_2018-08-06'
WHITE=(1,1,1)
def draw_qr(page, url, side=117, x=1474, y=2209):
    code = qrencoder.QRCode(None, qrencoder.QRErrorCorrectLevel.M)
    code.addData(url)
    code.make()
    units = code.getModuleCount()
    scale = side / (units + 8)
    page.draw_rect((x, y, x + side, y + side), color=None, fill=WHITE)
    shape = page.new_shape()
    for row in range(units):
        for col in range(units):
            if code.isDark(row, col):
                x0, y0 = x + (col + 4) * scale, y + (row + 4) * scale
                shape.draw_rect((x0, y0, x0 + scale, y0 + scale))
    shape.finish(color=None, fill=(0, 0, 0))
    shape.commit()
    page.insert_link({"kind": pdf.LINK_URI, "from": pdf.Rect(1090, y, x+side, y+side), "uri": url})


from pathlib import Path
import pymupdf as pdf, json, csv
from collections import defaultdict
from statistics import mean

from pathlib import Path
import pymupdf as pdf, json, csv
from collections import defaultdict
from statistics import mean

from pathlib import Path
import pymupdf as pdf, json, csv
from collections import defaultdict
from statistics import mean

from pathlib import Path
import pymupdf as pdf, json, csv
from collections import defaultdict
from statistics import mean

APP='https://yashraj-gaikwad.github.io/monsoon-runoff-benchmark/'
doc=pdf.open();p=doc.new_page(width=1750,height=2160)
fonts={}
for key,file in [('reg','calibri.ttf'),('bold','calibrib.ttf'),('title','cambriab.ttf')]:
 path='C:/Windows/Fonts/'+file
 fonts[key]=pdf.Font(fontfile=path);p.insert_font(fontname=key,fontfile=path)
ink=(.04,.15,.23);blue=(.02,.27,.56);rust=(.71,.23,.04);teal=(0,.36,.36);grey=(.22,.31,.37);grid=(.75,.82,.84);white=(1,1,1);pale=(.91,.96,.95)
def t(x,y,s,n=26,f='reg',c=ink,a=0):
 w=fonts[f].text_length(s,fontsize=n);x-=a*w
 assert x>=32 and x+w<=1718,(s,x,x+w)
 p.insert_text((x,y),s,fontsize=n,fontname=f,color=c)
def line(x,y,u,v,c=grid,w=1.4):p.draw_line((x,y),(u,v),color=c,width=w)
def box(x,y,u,v,c):p.draw_rect((x,y,u,v),color=None,fill=c)
def head(x,y,s):t(x,y,s,35,'title',teal)
def para(x,y,width,s,n=26):
 row=''
 for word in s.split():
  if fonts['reg'].text_length((row+' '+word).strip(),fontsize=n)>width:
   t(x,y,row,n);row='';y+=n*1.19
  row=(row+' '+word).strip()
 t(x,y,row,n);print(round(y),row)
diag=json.loads((RESULTS/'diagnostics.json').read_text())
data=json.loads((RESULTS/'results.json').read_text())
events=defaultdict(list)
for r in csv.DictReader((RESULTS/'held-out-predictions.csv').open()):
 if r['event_id']:events[r['event_id']].append(r)
def flow(r,k):return float(r[k+'_mm_day'])
def delta(rs):return mean(abs(flow(r,'penalty')-flow(r,'observed'))-abs(flow(r,'gru')-flow(r,'observed')) for r in rs)
assert len(events)==18 and sum(delta(v)<0 for v in events.values())==8
t(62,66,'CAMP 2027    /    IIT Kharagpur    /    3–5 January 2027',28,'bold',teal)
t(62,108,'Abstract 2.4.6     •     Poster P1-10',29,'bold')
for ref,rect in [(3,(1364,21,1550,145)),(4,(1572,24,1675,140))]:
 p.insert_image(rect,filename=str(ROOT/f'logo-{ref}.png'))
box(0,155,1750,359,ink)
for i,s in enumerate(['Catchment Runoff Modeling Using State-Space Networks','with Mass Conservation Constraints for Monsoon Flood Early Warning']):
 t(875,233+76*i,s,49,'title',white,.5)
box(0,359,1750,365,teal)
t(62,414,'Yashraj Abhay Gaikwad',34,'bold')
t(449,414,'School of Computing, Illinois Institute of Technology',27)
t(1688,414,'ygaikwad@hawk.illinoistech.edu',25,'reg',teal,1)
navy=ink
ocean=(.025,.43,.43);orange=(.79,.30,.09);slate=(.33,.45,.54);mist=(.94,.965,.97)
warm=(.735,.265,.065);ice=(.907,.95,.966);soft=(.93,.96,.95)
original=t
def t(x,y,s,n=26,f='reg',c=ink,a=0):
 original(x,y,s, max(n,27) if y>430 else n,f,c,a)
def b(x,y,v,n=27,c=ink,a=0):t(x,y,v,n,'bold',c,a)
def mid(x,y,v,n=27,c=ink):b(x,y,v,n,c,.5)
def dot(x,y,c,r=9):p.draw_circle((x,y),r,color=white,width=2,fill=c)
def arrow(x,y):
 line(x,y,x+53,y,teal,4)
 for dy in [-11,11]:line(x+40,y+dy,x+54,y,teal,4)
box(0,441,1750,569,soft)
for x,h,sub in [(285,'12 hours of observations','Local rain and river levels'),(855,'Forecast river height','1, 3, 6, 12 and 24 hours ahead'),(1435,'Check the target hour','Did the river reach the threshold?')]:
 mid(x,492,h,32,teal);t(x,535,sub,27,'reg',ink,.5)
arrow(532,504);arrow(1101,504)
head(62,627,'A 3 cm error can miss the start of danger')
b(1688,627,'Ganga at Ballia   /   15 July 2025',28,grey,1)
t(62,673,'At 06:00, two models predicted the height at noon. The river rose just 1.5 cm above the danger level.',29)
v=[float(r['height_m']) for r in csv.DictReader(open(ROOT/'ballia.csv'))][6:]
r=next(r for r in csv.DictReader(open(ROOT.parent/'expand/crossings.csv')) if r['target']=='Ballia' and r['time']=='2025-07-15T12' and r['lead']=='6' and r['level']=='danger')
X=lambda i:193+i*148
Y=lambda h:987-(float(h)-57.46)*1330
for val in [57.48,57.52,57.56,57.60,57.64]:
 y=Y(val);line(170,y,1106,y,grid);t(148,y+9,f'{val:.2f}',26,'reg',grey,1)
b(62,727,'Metres',25,grey)
for i,h in enumerate(v):
 if i:line(X(i-1),Y(v[i-1]),X(i),Y(h),blue,6)
 dot(X(i),Y(h),blue,8)
 t(X(i),1020,f'{6+i:02}:00',26,'bold' if i in [0,6] else 'reg',ink,.5)
p.draw_line((170,Y(r['threshold'])),(1106,Y(r['threshold'])),color=rust,width=3,dashes='[13 7] 0')
b(205,774,'Archived danger level',26,rust)
line(209,720,265,720,blue,5);dot(237,720,blue,8);b(285,728,'Observed river height',26,blue)
for j,(name,k,c) in enumerate([('Ridge   ·   hit','ridge5',teal),('Observed','measured',blue),('Danger level','threshold',rust),('LSTM   ·   miss','lstm5',warm)]):
 y=724+66*j;yy=Y(r[k])
 line(1093,yy,1134,yy,c,2);line(1134,yy,1195,y-9,c,2);line(1195,y-9,1220,y-9,c,2)
 if k in ['ridge5','lstm5']:dot(X(6),yy,c,10)
 b(1240,y,name,28,c);b(1688,y,f"{float(r[k]):.3f} m",29,c,1)
t(1240,983,'Six-hour forecasts for noon',26,'reg',grey)
line(62,1050,1688,1050,teal,3)
head(62,1104,'Six hours ahead, the ranking changed with the threshold')
b(1688,1103,'19 gauges   /   2025–2026',26,grey,1)
t(62,1147,'A start is the first hour at or above the level after 24 hours below it. A hit predicts it for that exact hour.',28)
scores={(r['model'],r['level']):r for r in csv.DictReader(open(ROOT.parent/'expand/metrics.csv')) if r['site']=='ALL' and r['lead']=='6'}
b(62,1202,'Method')
for x,label in [(618,'Mean absolute error (cm)'),(1010,'Danger hits'),(1286,'Warning hits'),(1567,'False danger hours')]:mid(x,1202,label,26)
for j in range(0,9,2):
 x=392+j*49;t(x,1243,str(j),24,'reg',grey,.5);line(x,1256,x,1507,grid)
for x,label in [(1010,'47 starts'),(1286,'92 starts'),(1567,'105,379 forecasts')]:t(x,1243,label,25,'reg',grey,.5)
for i,(k,lab) in enumerate(zip(['last','ridge5','tree','gru5','lstm5','ct5'],['Repeat level','Ridge regression','XGBoost','GRU','LSTM','State-space'])):
 y=1290+42*i;d=scores[k,'danger'];w=scores[k,'warning'];c=teal if i==1 else warm if i==4 else grey
 b(62,y,lab,27,c);val=float(d['mae_cm']);x=392+49*val
 dot(x,y-9,c,11);b(x+20,y,f'{val:.2f}',26,c)
 for xx,a in [(1010,d),(1286,w)]:
  u=int(a['caught24']);f=u/int(a['fresh24']);bg=tuple(1-(1-q)*f*1.25 for q in ocean)
  if u==max(int(scores[m,a['level']]['caught24']) for m in ['last','ridge5','tree','gru5','lstm5','ct5']):bg=teal
  box(xx-114,y-31,xx+114,y+7,bg);mid(xx,y,str(u),28,white if bg==teal else ink)
 mid(1567,y,d['false_hours'],27,c)
t(62,1547,'False hours count forecasts of danger when the river stayed below it. Linked gauges can share a storm.',26,'reg',grey)
line(62,1578,1688,1578,teal,3)
head(62,1628,'Did water accounting help daily runoff forecasts?')
b(1688,1627,'5 catchments   /   18 events   /   2015–2018',26,grey,1)
for x,c,lab in [(65,blue,'148 event days'),(354,ocean,'18 peak days')]:
 box(x,1656,x+24,1678,c);b(x+36,1676,lab,25)
b(938,1676,'Mean absolute error (mm/day)',24,grey,1)
for i,(lab,a,zv) in enumerate([('Repeat yesterday',11.74,18.29),('Linear regression*',9.90,16.99),('GRU',10.03,19.83),('GRU + penalty',10.23,19.83),('Two stores*',12.90,28.37)]):
 y=1720+45*i;t(62,y,lab,26)
 for j,val in enumerate([a,zv]):
  c=[blue,ocean][j];x=313+val*18.6;yy=y-22+17*j;box(313,yy,x,yy+13,c);b(x+12,yy+16,f'{val:.2f}',25,c)
line(973,1652,973,1914)
b(1008,1681,'Neither water budget beat the GRU.',30,teal)
para(1008,1729,682,'Both GRUs used 14 days of rain, runoff and estimated storage. The penalty used a water supply estimate that runoff exceeded on 23% of test days.',26)
para(1008,1852,678,'Two stores balanced water over 14 days. Hourly models had no water budget.',26)
box(0,1932,1750,2160,ink)
t(62,1979,'Ridge led at danger level. LSTM and XGBoost tied at warning level.',33,'title',white)
t(62,2019,'Upstream data raised GRU danger hits from 5 to 14 and false hours from 80 to 89.',27,'reg',white)
t(62,2058,'The 47 starts formed 18 groups by river and gaps of up to 72 hours.',27,'reg',white)
t(62,2097,'*I later tested linear regression and the two-store model on the same 2015–2018 data.',27,'reg',white)
t(62,2136,'CAMELS-IND v2.2   /   CWC archive via diagram-chasing   /   Thresholds need independent checks.',27,'reg',white)
for i,s1 in enumerate(['Scan to explore','all 19 gauges']):t(1468,2033+i*38,s1,28,'bold',white,1)
draw_qr(p,APP,side=188,x=1500,y=1950)
doc.subset_fonts()
out=pdf.open();q=out.new_page(width=2520,height=2952)
q.show_pdf_page(q.rect,doc,0)
q.insert_link({'kind':pdf.LINK_URI,'uri':APP,'from':pdf.Rect(1500,1950,1688,2138)*pdf.Matrix(2952/2160,2952/2160)+ (64,0,64,0)})
out.save(ROOT/'CAMP-River-35x41.pdf',garbage=4,deflate=True)

a=pdf.open();pa=a.new_page(width=594*72/25.4,height=841*72/25.4)
pa.show_pdf_page(pa.rect,doc,0)
rect=pdf.Rect(1500,1950,1688,2138)
scale=pa.rect.width/1750
pa.insert_link({'kind':pdf.LINK_URI,'from':rect*pdf.Matrix(scale,scale)+(0,(pa.rect.height-2160*scale)/2,0,(pa.rect.height-2160*scale)/2),'uri':APP})
a.save(ROOT/'CAMP-River-A1.pdf',deflate=True,garbage=4)
