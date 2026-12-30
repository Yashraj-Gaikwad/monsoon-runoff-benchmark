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
box(0,436,1750,490,pale)
t(875,472,'Can a neural network predict when high river flows will start during the monsoon?',32,'bold',teal,.5)
head(62,536,'The idea behind the forecast')
para(62,578,638,'Rain and water stored in the catchment feed the river. Could we improve tomorrow’s forecast by teaching the model to respect that water budget?',25)
head(736,536,'How I tested it')
for x,h,b in [(736,'14 days of data','Rain, runoff, storage'),(1076,'Neural network','With or without a penalty'),(1431,'Next day','Predict runoff')]:
 w=287 if x==736 else 305 if x==1076 else 257
 box(x,550,x+w,635,pale);t(x+w/2,584,h,27,'bold',teal,.5);t(x+w/2,618,b,23,'reg',ink,.5)
for x in [1049,1406]:t(x,603,'→',32,'bold',teal,.5)
t(62,674,'A gated recurrent unit (GRU) remembers recent rain and runoff. I trained it on five Indian catchments, with and without a soft penalty.',25)
t(62,705,'The penalty added a cost for predicting more runoff than stored water plus rain. Next-day rain was used only for training and checks.',25)
box(0,724,1750,892,ink)
t(875,771,'The penalty reduced forecasts above the water estimate. Average error did not improve.',36,'title',white,.5)
for x,h,val in [(301,'Forecasts above the water estimate','24.2% → 21.5%'),(875,'Average error on event days','10.03 → 10.23 mm/day'),(1449,'Events with lower error','8 of 18')]:
 t(x,819,h,25,'reg',white,.5);t(x,870,val,41,'bold',white,.5)
for x in [568,1182]:line(x,800,x,871,(.28,.48,.54))
head(62,950,'Runoff at Bantwal, August 2018')
head(966,950,'Where did the penalty help?')
t(62,992,'Nethravathi River   /   Daily runoff (mm/day)',25,'reg',grey)
t(966,992,'Change in mean absolute error (mm/day)',25,'reg',grey)
rs=events[FLOOD_EVENT]
X=lambda i:132+i*54
Y=lambda v:1340-v*2.58
for v in range(0,101,20):
 line(132,Y(v),888,Y(v));t(115,Y(v)+7,str(v),23,'reg',grey,1)
for i in range(0,15,2):t(X(i),1375,str(i+6),23,'reg',grey,.5)
t(510,1410,'Day of August',23,'reg',grey,.5)
ht=Y(flow(rs[0],'threshold'))
p.draw_line((132,ht),(888,ht),color=(.44,.22,.54),width=2,dashes='[8 6] 0')
t(888,992,'High flow ≥ 63.38',23,'bold',(.44,.22,.54),1)
for k,name,c,lx in [('persistence','Persistence',grey,274),('gru','GRU',rust,504),('penalty','GRU + penalty',blue,645),('observed','Observed',ink,65)]:
 dash='[12 7] 0' if k=='gru' else ('[3 6] 0' if k=='persistence' else None)
 p.draw_line((lx,1034),(lx+54,1034),color=c,width=4,dashes=dash)
 t(lx+65,1042,name,24)
 pts=[(X(i),Y(flow(r,k))) for i,r in enumerate(rs)]
 if k=='observed':
  for i,(x,y) in enumerate(pts):
   if i and y<1340 and pts[i-1][1]<1340:line(*pts[i-1],x,y,c,3)
   p.draw_circle((x,y),5,color=c,fill=c if y<1340 else white,width=2)
 else:p.draw_polyline(pts,color=c,width=4,dashes=dash)
def dx(v):return 1372+86*v
for i in (1,3):box(954,1048+58*i,1688,1106+58*i,(.93,.96,.97))
for v in [-2,-1,0,1,2,3]:
 line(dx(v),1050,dx(v),1340,ink if not v else grid,3 if not v else 1)
 t(dx(v),1375,str(v),23,'reg',grey,.5)
t(1200,1038,'Lower error',23,'bold',blue)
t(1675,1038,'Higher error',23,'bold',rust,1)
for i,g in enumerate(data['gauges']):
 vals=[delta(v) for k,v in events.items() if k.startswith(g['id'])]
 y=1077+58*i
 t(966,y+7,g['name'],23,'bold');line(1200,y,1675,y)
 for j,v in enumerate(vals):
  yy=y+(j-(len(vals)-1)/2)*12;color=blue if v<0 else rust
  line(dx(0),yy,dx(v),yy,color,2);p.draw_circle((dx(v),yy),5,color=color,fill=color)
t(1437,1410,'Each dot represents one event',23,'reg',grey,.5)
t(1266,1256,'Aug −1.38',20,'bold',blue,.5)
t(1658,1244,'Jul +3.35',20,'bold',rust,1)
para(62,1447,842,'Three recorded zeros (open circles) account for 74% of the drop in error. Their reliability is uncertain.',23)
para(966,1447,725,'Left of zero means lower error with the penalty. Bantwal had the largest drop in August and the largest rise in July.',23)
line(62,1505,1688,1505)
head(62,1551,'How well did the forecasts detect high flows?')
t(1688,1549,'2015–2018 monsoons   /   148 event days',24,'reg',grey,1)
xs=[62,665,914,1180,1395,1688]
for x,h in zip(xs,['Forecast','Event error','Peak-day error','High days hit / 35','False highs','First days hit / 18']):t(x,1593,h,26,'bold',ink,int(x!=62))
line(62,1605,1688,1605,ink)
for i,(name,m) in enumerate(zip(['Persistence (repeat yesterday)','GRU','GRU with penalty','Linear regression*'],[*diag['original'].values(),diag['sensitivity']['linear']])):
 y=1638+37*i
 if i==2:box(54,y-28,1696,y+8,pale)
 t(62,y,name,26)
 for x,v in zip(xs[1:],[f"{m['event_mae']:.2f}",f"{m['peak_day_mae']:.2f}",m['hits'],m['false'],m['first']]):t(x,y,str(v),27,'bold',ink,1)
line(62,1761,1688,1761,ink)
t(62,1792,'Mean absolute error (mm/day) covers 148 event days or 18 observed peak dates. Of 35 high days across 1,913 test gauge-days, 34 fell in these events.',22)
t(62,1820,'Persistence repeats yesterday’s flow, so it cannot catch the first high day.   *Linear regression was a follow-up using the same test years.',22)
head(62,1864,'How reliable was the water budget?')
para(62,1898,688,'Even measured runoff exceeded the estimate on 22.9% of days. Removing 22 days with zero flow that day or the day before still gave a higher error with the penalty (8.26 vs 7.58 mm/day).',23)
head(786,1864,'Could this give an early warning?')
para(786,1898,670,'Both GRUs missed the first high day in all 18 events. The penalty encouraged water balance without enforcing it. These daily forecasts need more testing before they can guide flood warnings.',23)
draw_qr(p,APP,side=195,x=1494,y=1805)
t(1591,2017,'Explore 18 events',21,'bold',teal,.5)
t(62,1989,'Training 1980–2009   /   Validation 2010–2014   /   Test 2015–2018   •   Three runs per GRU   •   The extra zero-flow check may exclude real low flows.',21,'reg',grey)
t(62,2020,'CAMELS-IND v2.2   •   High flow: top 5% of past monsoon flows at each gauge   •   Error change +0.20 mm/day (95% bootstrap interval −0.25 to +0.70)',20,'reg',grey)
doc.subset_fonts()
out=pdf.open();q=out.new_page(width=2520,height=2952);q.show_pdf_page(q.rect,doc,0)
q.insert_link({'kind':pdf.LINK_URI,'uri':APP,'from':pdf.Rect(1494,1805,1689,2020)*pdf.Matrix(1.44,1.44)})
out.set_metadata({'title':'CAMP 2027 | Monsoon runoff forecasts | P1-10','author':'Yashraj Abhay Gaikwad'})
out.save(ROOT/'CAMP-2027-Poster-35x41-PRINT.pdf',garbage=4,deflate=True)
