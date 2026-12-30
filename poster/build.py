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
t(875,478,'Can a water budget improve runoff forecasts? Can a model spot a rising river in time?',36,'title',teal,.5)
t(875,515,'I tested daily runoff and hourly river height separately. The water budget applies only to the daily test.',26,'reg',ink,.5)
E=RESULTS.parent.parent/'camp_extension'
s=json.loads((E/'scores.json').read_text())
def row(y,xx,ls,b=False,c=ink):
 for j,(x,v) in enumerate(zip(xx,ls)):t(x,y,str(v),25,'bold' if b else 'reg',c,int(j!=0))
def section(y,n,name):
 box(62,y-34,111,y+10,teal);t(86,y,n,30,'bold',white,.5);head(130,y,name)
section(600,'1','Daily runoff   /   Did water accounting improve the forecast?')
t(1688,599,'Five Indian catchments   •   2015–2018',24,'bold',grey,1)
para(62,652,630,'I used 14 days of rain and river data to predict the next day’s runoff. A gated recurrent unit (GRU) learns which past conditions to remember.',26)
para(62,801,630,'I tried two ways to use a water budget. One penalised forecasts above estimated supply. A separate model split water between two stores and tracked how much left or stayed.',26)
t(744,650,'Mean absolute error on 148 event days (mm/day)   •   Lower is better',25,'bold',grey)
rows=[('Repeat yesterday',s['daily']['persistence'][1]),('Linear regression*',diag['sensitivity']['linear']['event_mae']),('GRU',s['daily']['gru'][1]),('GRU with penalty',s['daily']['penalty'][1]),('Two water stores',s['daily']['mean'][1])]
for i,(label,val) in enumerate(rows):
 y=711+i*48;t(744,y,label,26,'bold' if i==4 else 'reg')
 box(995,y-22,995+val*45,y+1,[grey,grey,blue,teal,rust][i]);t(1012+val*45,y,format(val,'.2f'),26,'bold')
t(744,955,'*Follow-up on the same test years. The two-store model balanced water within each window.',22,'reg',grey)
t(62,952,'18 events   /   CAMELS-IND   /   Three runs per neural model',22,'reg',grey)
box(62,977,1688,1033,pale)
t(875,1014,'Neither approach improved average error. Peak-day error rose from 19.83 to 28.37 mm/day with the two-store model.',27,'bold',teal,.5)
section(1095,'2','Hourly river levels   /   How close were the forecasts?')
t(1688,1094,'Two river systems   •   2025–2026',24,'bold',grey,1)
para(62,1147,628,'A separate GRU used 12 hours of local and upstream river levels plus local rain readings, usually recorded every three hours.',26)
para(62,1286,628,'At Neamatighat, a simple linear model was closest on average. At Bantwal, repeating the latest level worked best.',26)
t(744,1147,'Average absolute error in river height (cm)   •   Lower is better',25,'bold',grey)
xx=[744,1066,1304,1516,1680]
row(1198,xx,['Gauge','Ahead','Repeat last','Linear (ridge)','GRU'],True)
line(744,1213,1688,1213)
for i in range(4):
 group=s['hourly'][i*6:i*6+6];name,lead=group[0][0].split('_');y=1251+i*42
 if i==3:box(736,y-29,1688,y+9,pale)
 row(y,xx,[name,lead,*[format(m[3]*100,'.2f') for m in group[::2]]],i==3)
line(62,1416,1688,1416)
section(1475,'3','Early warning   /   Did the forecast catch the first hour above danger level?')
t(62,1524,'Neamatighat, Brahmaputra   •   Danger level 85.54 m   •   Forecasts issued six hours earlier',27,'bold',grey)
cross=[r for r in csv.DictReader((E/'Neamatighat_6h.csv').open()) if float(r['previous'])<85.54<=float(r['observed'])]
assert len(cross)==3
xx=[62,464,684,888]
row(1582,xx,['Crossing date','Measured','GRU forecast','Result'],True)
line(62,1596,896,1596)
for i,r in enumerate(cross):
 hit=float(r['gru'])>=85.54
 row(1641+i*49,xx,[['25 June 2025','29 June 2026','19 July 2026'][i],r['observed']+' m',format(float(r['gru']),'.2f')+' m','Hit' if hit else 'Miss'],True,teal if hit else rust)
t(62,1783,'Both simpler forecasts missed all three crossings.',24,'reg',grey)
t(968,1600,'2 of 3 crossings caught',45,'title',teal)
t(968,1650,'16 false-high hours',35,'bold',rust)
para(968,1694,710,'These are hours below the danger line when the GRU predicted danger. At one hour ahead it missed both crossings with complete data.',25)
line(62,1811,1688,1811,teal,3)
head(62,1865,'What this means for flood warnings')
para(62,1912,1355,'A small average error can still hide a missed crossing. The six-hour result comes from only three crossings, and individual training runs caught 3, 0 and 3. These forecasts need independent testing before use in public warnings.',27)
t(62,2007,'CAMELS-IND v2.2  •  Central Water Commission via diagram-chasing/cwc-flood-forecasts  •  CWC 2025 SOP, p. 12',22,'reg',grey)
draw_qr(p,APP,side=190,x=1494,y=1818)
t(1589,2020,'Explore the data',21,'bold',teal,.5)


doc.subset_fonts()
out=pdf.open();q=out.new_page(width=2520,height=2952);q.show_pdf_page(q.rect,doc,0)
q.insert_link({'kind':pdf.LINK_URI,'uri':APP,'from':pdf.Rect(1494,1805,1689,2020)*pdf.Matrix(1.44,1.44)})
out.set_metadata({'title':'CAMP 2027 | Monsoon runoff forecasts | P1-10','author':'Yashraj Abhay Gaikwad'})
out.save(ROOT/'CAMP-2027-Poster-35x41-PRINT.pdf',garbage=4,deflate=True)
