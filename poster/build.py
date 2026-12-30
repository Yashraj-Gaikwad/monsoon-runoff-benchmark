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
box(0,436,1750,535,pale)
t(875,478,'Did water accounting help? Which forecasts caught a rising river?',36,'title',teal,.5)
t(875,515,'Daily runoff and hourly river height were separate tests. Only the daily models used water accounting.',26,'reg',ink,.5)
E=RESULTS.parent.parent/'camp_extension'
s=json.loads((E/'scores.json').read_text())
def row(y,xx,ls,b=False,c=ink):
 for j,(x,v) in enumerate(zip(xx,ls)):t(x,y,str(v),25,'bold' if b else 'reg',c,int(j!=0))
def section(y,n,name):
 box(62,y-34,111,y+10,teal);t(86,y,n,30,'bold',white,.5);head(130,y,name)
section(600,'1','Daily runoff   /   Adding a water budget did not lower average error')
t(1688,599,'Five Indian catchments   •   2015–2018',24,'bold',grey,1)
para(62,652,630,'A gated recurrent unit (GRU) learns which inputs to remember. Both GRUs used 14 days of rain, runoff and estimated fast and slow storage to predict next-day runoff.',25)
para(62,801,630,'I trained one GRU with a penalty for exceeding estimated water supply. Observed runoff exceeded that estimate on 23% of test days. A separate model balanced water in two stores within each 14-day window.',25)
t(744,650,'Mean absolute error on 148 event days (mm/day)   •   Lower is better',25,'bold',grey)
rows=[('Repeat yesterday',s['daily']['persistence'][1]),('Linear regression*',diag['sensitivity']['linear']['event_mae']),('GRU',s['daily']['gru'][1]),('GRU with penalty',s['daily']['penalty'][1]),('Two water stores*',s['daily']['mean'][1])]
for i,(label,val) in enumerate(rows):
 y=711+i*48;t(744,y,label,26,'bold' if i==4 else 'reg')
 box(995,y-22,995+val*45,y+1,[grey,grey,blue,teal,rust][i]);t(1012+val*45,y,format(val,'.2f'),26,'bold')
t(744,955,'*Linear regression and the two-store model reused the same test years.',22,'reg',grey)
t(62,952,'18 events   /   CAMELS-IND   /   Three runs per neural model',22,'reg',grey)
box(62,977,1688,1033,pale)
t(875,1014,'Peak-day error (mm/day) was 16.99 for linear regression, 19.83 for both GRUs and 28.37 for two stores.',27,'bold',teal,.5)
section(1097,'2','Hourly river height   /   Can we spot the start of danger?')
t(1688,1097,'19 gauges   •   Four river systems   •   2025–2026',24,'bold',grey,1)
para(62,1149,1626,'I tested 105,379 forecasts on past data at each lead time (1, 3, 6, 12 and 24 hours). Models used 12 hours of local and upstream river readings and local rain. The hourly models had no water budget.',27)
head(62,1266,'Six hours ahead')
head(956,1266,'What counts as a hit?')
para(956,1314,730,'A start is the first hour at or above the archived danger level after 24 hours below it. A hit predicts that level or higher for that exact hour. I used CWC archive levels without independent verification.',25)
rows={r['model']:r for r in csv.DictReader(open(ROOT.parent/'expand/metrics.csv')) if r['site']=='ALL' and r['level']=='danger' and r['lead']=='6'}
xx=[62,474,670,873]
row(1322,xx,['Model','Error (cm)','Hits / 47','False hours'],True,grey)
for j,(k,name) in enumerate(zip(['last','ridge5','tree','gru5','lstm5','ct5'],['Repeat current level','Ridge regression','XGBoost','GRU','LSTM','State-space'])):
 y=1380+j*52;r=rows[k];line(62,y-36,873,y-36)
 if j in (1,4):box(55,y-34,882,y+14,pale)
 row(y,xx,[name,format(float(r['mae_cm']),'.2f'),r['caught24'],r['false_hours']],j in (1,4))
para(62,1701,825,'Error is the average absolute difference in height. False hours count forecasts of danger when the river was below the line. Several may belong to one storm.',24)
head(956,1482,'Did upstream readings help the GRU?')
for i,(k,name) in enumerate([('gru2','Local height'),('gru3','+ local rain'),('gru5','+ upstream height')]):
 y=1542+i*53;v=int(rows[k]['caught24']);t(956,y,name,26);box(1190,y-24,1190+v*26,y,teal if i==2 else grey);t(1206+v*26,y,str(v)+' hits',25,'bold')
para(956,1701,730,'Adding upstream height to the GRU raised hits from 5 to 14. False hours also rose from 80 to 89. Each row adds one input to the previous row.',24)
line(62,1811,1688,1811,teal,3)
head(62,1865,'Six hours ahead, the ranking changed with the threshold')
para(62,1911,1360,'LSTM had the lowest average error. Ridge caught more danger starts (18 vs 11 of 47), but LSTM caught more warning starts (29 vs 22 of 92). The 47 danger starts formed 18 groups when linked by river and gaps of up to 72 hours. These forecasts still need live testing.',25)
t(62,2018,'CAMELS-IND v2.2   •   Central Water Commission via diagram-chasing/cwc-flood-forecasts   •   Exploratory study',22,'reg',grey)
draw_qr(p,APP,side=190,x=1494,y=1818)
t(1589,2020,'Explore results',21,'bold',teal,.5)
doc.subset_fonts()
out=pdf.open();q=out.new_page(width=2520,height=2952);q.show_pdf_page(q.rect,doc,0)
q.insert_link({'kind':pdf.LINK_URI,'uri':APP,'from':pdf.Rect(1494,1805,1689,2020)*pdf.Matrix(1.44,1.44)})
out.set_metadata({'title':'CAMP 2027 | Monsoon runoff forecasts | P1-10','author':'Yashraj Abhay Gaikwad'})
out.save(ROOT/'CAMP-2027-Poster-35x41-PRINT.pdf',garbage=4,deflate=True)
