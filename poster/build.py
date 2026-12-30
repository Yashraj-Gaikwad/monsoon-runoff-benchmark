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
doc=pdf.open();p=doc.new_page(width=1750,height=2050)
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
def label(x,y,s,c=teal):t(x,y,s,24,'bold',c)
def dot(x,y,c,n=7):p.draw_circle((x,y),n,color=white,fill=c,width=1.6)
def bar(x,y,w,c):box(x,y-16,x+w,y+3,c)
def txt(x,y,s):t(x,y,s,24,'reg',grey)
def section(y,n,title,detail):
 line(62,y-44,1688,y-44,teal,3)
 t(62,y,n,32,'bold',teal);t(127,y,title,36,'title')
 t(1688,y,detail,24,'bold',grey,1)
section(500,'01','Does a water budget improve daily runoff forecasts?','5 catchments  /  18 events  /  2015–2018')
txt(62,548,'Both GRUs used 14 days of rain, runoff and estimated fast and slow storage to predict next-day runoff.')
label(62,609,'Mean absolute error (mm/day)')
label(419,609,'148 event days');label(1060,609,'18 peak days')
daily=[('Repeat yesterday',11.74,18.29),('Linear regression*',9.90,16.99),('GRU',10.03,19.83),('GRU + penalty',10.23,19.83),('Two water stores*',12.90,28.37)]
for j,(name,a,b) in enumerate(daily):
 y=660+j*45;c=[slate,ocean,blue,slate,slate][j]
 t(62,y,name,27,'bold' if j==1 else 'reg')
 for x,v in [(419,a),(1060,b)]:
  bar(x,y,17.7*v,c);t(x+17.7*v+14,y,f'{v:.2f}',26,'bold',c if j==1 else ink)
for x in [419,1060]:line(x,628,x,849,grid,2)
txt(62,887,'*Follow-ups reused the test years. The two-store model balanced water within each 14-day window.')
t(62,930,'Neither water budget reduced event error. Runoff exceeded the estimated supply on 23% of test days.',27,'bold',teal)
section(1010,'02','Which models caught a rising river six hours ahead?','19 gauges  /  4 river systems  /  2025–2026')
txt(62,1056,'105,379 forecasts from historical records. A start is the first hour at or above the archived level after 24 hours below it.')
txt(62,1092,'A hit requires predicting that crossing for the exact hour. These hourly models used no water budget.')
scores={(r['model'],r['level']):r for r in csv.DictReader(open(ROOT.parent/'expand/metrics.csv')) if r['site']=='ALL' and r['lead']=='6'}
for x,s in [(62,'Model'),(328,'Height error (cm)'),(675,'Danger hits / 47'),(1045,'Warning hits / 92'),(1450,'False danger hours')]:label(x,1157,s)
for i,(k,name) in enumerate(zip(['last','ridge5','tree','gru5','lstm5','ct5'],['Repeat level','Ridge regression','XGBoost','GRU','LSTM','State-space'])):
 r=scores[k,'danger'];w=scores[k,'warning'];y=1214+48*i
 c={'ridge5':ocean,'lstm5':orange}.get(k,slate)
 if i in (1,4):box(52,y-33,1698,y+12,pale if i==1 else (1,.95,.91))
 t(62,y,name,26,'bold' if i in (1,4) else 'reg')
 for x,num,fac in [(328,format(float(r['mae_cm']),'.2f'),32),(675,r['caught24'],14),(1045,w['caught24'],9)]:
  width=float(num)*fac
  if width:bar(x,y,width,c)
  t(x+width+13,y,num,26,'bold')
 t(1640,y,r['false_hours'],26,'bold',ink,1)
txt(62,1503,'Error is the mean absolute difference in height. False hours count high forecasts when the river stayed below danger.')
line(62,1532,1688,1532)
t(62,1581,'One crossing at Ballia',32,'title')
txt(62,1620,'15 July 2025  /  Forecast issued at 06:00 for noon')
# Ballia observations from the hourly archive. Exported by the release check.
v=[float(row['height_m']) for row in csv.DictReader((ROOT/'ballia.csv').open())]
r=next(r for r in csv.DictReader(open(ROOT.parent/'expand/crossings.csv')) if r['target']=='Ballia' and r['time']=='2025-07-15T12' and r['lead']=='6' and r['level']=='danger')
def Y(m):return 1780-(float(m)-57.34)*395
def X(i):return 80+i*40
for i in range(12):line(X(i),Y(v[i]),X(i+1),Y(v[i+1]),ink,5)
p.draw_line((80,Y(r['threshold'])),(598,Y(r['threshold'])),color=rust,dashes='[8 6] 0',width=2)
for i in [0,6,12]:
 dot(X(i),Y(v[i]),ink);t(X(i),1816,['00:00','06:00','12:00'][i//6],22,'bold',grey,.5)
for i,(lab,key,c) in enumerate([('Ridge','ridge5',ocean),('Observed','measured',ink),('Danger','threshold',rust),('LSTM','lstm5',orange)]):
 y=1660+i*41
 if key in ['ridge5','lstm5']:dot(585,Y(r[key]),c,6)
 t(632,y,lab,24,'bold',c);t(944,y,f"{float(r[key]):.3f} m",24,'bold',c,1)
line(981,1555,981,1810)
t(1021,1581,'Did upstream data help?',32,'title')
txt(1021,1620,'GRU danger hits  /  47 starts')
for i,(k,lab) in enumerate([('gru2','Local height'),('gru3','+ local rain'),('gru5','+ upstream height')]):
 y=1675+i*47;n=int(scores[k,'danger']['caught24']);t(1021,y,lab,25);bar(1255,y,n*25,slate if i!=2 else ocean);t(1268+n*25,y,str(n),26,'bold')
txt(1021,1815,'False hours rose from 80 to 89 with upstream data.')
box(0,1841,1750,2050,ink)
t(62,1895,'The ranking changed with the threshold',37,'title',white)
t(62,1941,'Ridge caught more danger starts (18 vs 11). LSTM caught more warning starts (29 vs 22).',26,'bold',white)
t(62,1982,'The 47 danger starts formed 18 groups by river and gaps of up to 72 hours. Live testing is still needed.',24,'reg',white)
t(62,2023,'CAMELS-IND v2.2   /   CWC via diagram-chasing/cwc-flood-forecasts   /   Archive levels not independently verified',22,'reg',white)
t(1460,1910,'Explore all',23,'bold',white,1)
t(1460,1940,'19 gauges',23,'bold',white,1)
draw_qr(p,APP,side=179,x=1504,y=1856)
doc.subset_fonts()
out=pdf.open();q=out.new_page(width=2520,height=2952);q.show_pdf_page(q.rect,doc,0)
q.insert_link({'kind':pdf.LINK_URI,'uri':APP,'from':pdf.Rect(1504,1856,1683,2035)*pdf.Matrix(1.44,1.44)})
out.set_metadata({'title':'CAMP 2027 | Monsoon runoff forecasts | P1-10','author':'Yashraj Abhay Gaikwad'})
out.save(ROOT/'CAMP-2027-Poster-35x41-PRINT.pdf',garbage=4,deflate=True)

# Fit the complete original artwork to A1, as printed for CAMP.
a1=pdf.open()
sheet=a1.new_page(width=594*72/25.4,height=841*72/25.4)
sheet.show_pdf_page(sheet.rect,out,0)
scale=sheet.rect.width/q.rect.width
dy=(sheet.rect.height-q.rect.height*scale)/2
sheet.insert_link({'kind':pdf.LINK_URI,'from':pdf.Rect(1504,1856,1683,2035)*pdf.Matrix(1.44*scale,1.44*scale)+(0,dy,0,dy),'uri':APP})
a1.save(ROOT/'CAMP-2027-Poster-A1.pdf',garbage=4,deflate=True)
