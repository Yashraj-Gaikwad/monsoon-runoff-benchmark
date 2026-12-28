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


APP='https://yashraj-gaikwad.github.io/monsoon-runoff-benchmark/'
import pymupdf as pdf, csv, json
from statistics import mean
from collections import defaultdict
from datetime import date

doc=pdf.open()

p=doc.new_page(width=1683.78,height=2383.937)
fonts={}
for key,file in zip(['reg','bold','serif','title'],['calibri.ttf','calibrib.ttf','cambria.ttc','cambriab.ttf']):
    path='C:/Windows/Fonts/'+file
    fonts[key]=pdf.Font(fontfile=path)
    p.insert_font(fontname=key,fontfile=path)
ink=(.075,.11,.15)
blue=(.055,.29,.53)
rust=(.73,.25,.07)
grey=(.28,.33,.38)
grid=(.80,.83,.86)
def t(x,y,s,n=29,f='reg',c=ink,a=0):
    w=fonts[f].text_length(s,fontsize=n)
    x-=a*w
    assert x>=40 and x+w<1645,(s,x+w)
    p.insert_text((x,y),s,fontsize=n,fontname=f,color=c)
def line(x,y,u,v,c=grid,w=1.4):
    p.draw_line((x,y),(u,v),color=c,width=w)
def para(x,y,width,s,n=28):
    row=''
    for word in s.split():
        test=(row+' '+word).strip()
        if fonts['reg'].text_length(test,fontsize=n)>width:
            t(x,y,row,n)
            y+=n*1.22
            row=word
        else: row=test
    t(x,y,row,n)
    print(row,y)
def head(x,y,s): t(x,y,s,39,'title',blue)
data=json.loads((RESULTS/'results.json').read_text())
rows=list(csv.DictReader((RESULTS/'held-out-predictions.csv').open()))
events=defaultdict(list)
for r in rows:
    if r['event_id']: events[r['event_id']].append(r)
def flow(r,k): return float(r[k+'_mm_day'])
def delta(rs):
    return mean(abs(flow(r,'penalty')-flow(r,'observed'))-abs(flow(r,'gru')-flow(r,'observed')) for r in rs)
print(len(rows),sum(map(len,events.values())),sum(delta(rs)<0 for rs in events.values()))
# Insert only the logo image streams. Never embed an old page.
for ref,rect in [(3,(1355.78,50,1505.78,150)),(4,(1517.78,58,1585.78,134.5))]:
    p.insert_image(pdf.Rect(rect),filename=str(ROOT/f'logo-{ref}.png'))
diag=json.loads((RESULTS/'diagnostics.json').read_text())
ex=diag['experiments']
t(74,68,'CAMP 2027     /     IIT Kharagpur     /     3–5 January 2027',28,'bold',blue)
t(74,110,'Abstract 2.4.6     •     Poster P1-10',26,'reg',grey)
for i,s in enumerate(['Catchment Runoff Modeling Using State-Space','Networks with Mass Conservation Constraints','for Monsoon Flood Early Warning']):
    t(70,206+i*74,s,67,'title')
t(74,408,'A daily GRU pilot with a soft water-availability penalty',37,'bold',blue)
t(74,458,'Yashraj Abhay Gaikwad',31,'bold')
t(408,458,'School of Computing, Illinois Institute of Technology',26)
t(1610,458,'ygaikwad@hawk.illinoistech.edu',24,'reg',blue,1)
line(74,490,1610,490,blue,3)
t(74,547,'Fewer proxy exceedances did not translate into better high-flow forecasts',42,'title',blue)
para(74,589,1518,'The penalty reduced forecasts above estimated water availability from 24.2% to 21.5%. Observed runoff also exceeded this proxy on 438 of 1,913 days (22.9%). Event error rose from 10.03 to 10.23 mm/day. All three original models missed the first high day in every event (0/18 detected).',27)
t(74,692,'14 days of rain, runoff and estimated storage   →   gated recurrent unit (GRU)   →   next-day runoff depth',28,'bold',ink)
t(74,730,'The abstract described hourly warnings. This daily study does not establish exact conservation, improved peaks or operational warning skill.',23,'reg',grey)
line(74,755,1610,755)
head(74,807,'Runoff at Bantwal, August 2018')
head(977,807,'Change in MAE by event')
t(74,852,'Nethravathi River  ·  Daily runoff (mm/day)',26,'reg',grey)
t(977,852,'Penalized GRU minus GRU (mm/day)',26,'reg',grey)
rs=events[FLOOD_EVENT]
X=lambda i:142+i*54
Y=lambda v:1320-v*3.8
for v in range(0,101,20):
    line(142,Y(v),898,Y(v))
    t(125,Y(v)+8,str(v),24,'reg',grey,1)
for i in range(0,15,2): t(X(i),1356,str(i+6),24,'reg',grey,.5)
t(520,1395,'Day of August',25,'reg',grey,.5)
ht=Y(float(rs[0]['threshold_mm_day']))
p.draw_line((142,ht),(898,ht),color=(.44,.22,.54),width=2,dashes='[8 6] 0')
t(898,852,'P95 = 63.38',23,'bold',(.44,.22,.54),1)
for k,name,c,lx in [('persistence','Persistence',grey,290),('gru','GRU',rust,514),('penalty','GRU + penalty',blue,651),('observed','Observed',ink,78)]:
    dash='[12 7] 0' if k=='gru' else ('[3 6] 0' if k=='persistence' else None)
    p.draw_line((lx,896),(lx+54,896),color=c,width=4,dashes=dash)
    t(lx+65,904,name,25)
    pts=[(X(i),Y(flow(r,k))) for i,r in enumerate(rs)]
    if k=='observed':
        for i,(x,y) in enumerate(pts):
            if i and y<1320 and pts[i-1][1]<1320: line(*pts[i-1],x,y,c,3)
            p.draw_circle((x,y),5,color=c,fill=c if y<1320 else (1,1,1),width=2)
    else: p.draw_polyline(pts,color=c,width=4,dashes=dash)
def dx(v): return 1324+78*v
for v in [-2,-1,0,1,2,3]:
    line(dx(v),909,dx(v),1320,grey if not v else grid,2 if not v else 1)
    t(dx(v),1356,str(v),24,'reg',grey,.5)
t(1168,895,'Lower error',23,'bold',blue)
t(1598,895,'Higher error',23,'bold',rust,1)
for i,g in enumerate(data['gauges']):
    vals=[delta(v) for k,v in events.items() if k.startswith(g['id'])]
    y=945+83*i
    t(977,y+8,g['name'],23,'bold')
    line(1168,y,1600,y)
    for j,v in enumerate(vals):
        yy=y+(j-(len(vals)-1)/2)*15
        color=blue if v<0 else rust
        line(dx(0),yy,dx(v),yy,color,2)
        p.draw_circle((dx(v),yy),6,color=color,fill=color)
t(1215,1239,'Aug 2018',20,'bold',blue,.5)
t(1580,1192,'Jul 2018',20,'bold',rust,1)
t(1384,1395,'Each point represents one event',24,'reg',grey,.5)
para(74,1446,850,'Fig. 1   This documented flood case showed the largest reduction in error. Open circles mark archived zeros, possibly gauge dropouts. The dashed purple line marks the local high-flow threshold.',24)
para(977,1446,630,'Fig. 2   Error fell in 8 of 18 events. Both extremes occurred at Bantwal. Each dot compares mean absolute error (MAE) over one event.',24)
line(74,1540,1610,1540)
head(74,1590,'Forecast comparison')
t(1610,1587,'Test monsoons 2015–2018    /    148 event days    /    35 high days',24,'reg',grey,1)
xs=[74,400,590,810,998,1135,1270,1410,1608]
for x,h,u in zip(xs,['Forecast','All MAE','Event MAE','Peak-day MAE','Timing MAE','Hits','False','Missed','Above proxy'],['','mm/day','mm/day','mm/day','days','days','highs','highs','% of days']):
    t(x,1636,h,24,'bold',ink,int(x!=74));t(x,1662,u,21,'reg',grey,int(x!=74))
line(74,1674,1610,1674,ink)
for i,(name,m) in enumerate(zip(['Persistence','GRU','GRU + penalty','Linear*'],[*diag['original'].values(),diag['sensitivity']['linear']])):
    y=1704+36*i
    t(74,y,name,26)
    vals=[f"{m[k]:.2f}" for k in ['all_mae','event_mae','peak_day_mae','timing_mae']]+[str(m[k]) for k in ['hits','false','miss']]+[f"{m['above_pct']:.1f}"]
    for x,v in zip(xs[1:],vals):t(x,y,v,26,'bold',ink,1)
line(74,1821,1610,1821,ink)
t(74,1851,'*Exploratory follow-up. Peak-day error uses the observed peak date. In 11 positive-flow windows, event MAE rose from 6.29 to 6.54 with the penalty.',21,'reg',grey)
head(74,1890,'Study design')
head(861,1890,'Exploratory follow-ups')
para(74,1932,742,'Five west-flowing CAMELS-IND gauges. Training 1980–2009, validation 2010–2014. GRUs average three seeds. Persistence repeats the last flow. Highs reach the training monsoon 95th percentile. We grouped highs up to seven days apart and added three days per side. Of 25 windows, 18 were complete.',24)
t(74,2099,'Loss = fit loss + λ × Smooth L1(positive scaled excess)',24,'bold',blue)
t(74,2130,'Proxy = fast + slow storage + next-day rain (training and checks only).',22,'reg',grey)
def em(k): return format(ex[k]['event_mae'],'.2f')
para(861,1932,743,f"We reused the test years. Masking storage changed event MAE from {em('stores_0')} to {em('masked_0')} mm/day at λ = 0 and from {em('stores_1')} to {em('masked_1')} at λ = 1. Of seven weights, validation selected λ = {diag['selected'][7:]} with storage inputs.",23)
para(861,2067,742,'At λ = 1 versus 0, MAE changed by +0.20 mm/day. The exploratory 95% paired event bootstrap interval spans −0.25 to +0.70. Events may be dependent.',23)
line(74,2161,1610,2161,blue,2)
t(74,2208,'What the comparison supports',32,'title',blue)
para(74,2240,1045,'Linear regression had lower event MAE than the original GRU and lower peak-day MAE than persistence. It caught 4/35 high days and 1/18 onsets, with 24 false highs. The proxy needs independent validation.',23)

t(74,2334,'CAMELS-IND v2.2  ·  doi:10.5281/zenodo.14999580       Hoedt et al. (2021), ICML 139       Frame et al. (2022), HESS 26, 3377',21,'reg',grey)
t(1392,2245,'Explore all 18 events',24,'bold',blue,1)
t(1392,2280,'Forecasts and data',21,'reg',grey,1)
draw_qr(p,APP,side=204,x=1406,y=2158)
p.insert_link(dict(kind=pdf.LINK_URI,uri=data['data'],**{'from':pdf.Rect(74,2300,496,2345)}))
doc.set_metadata({'author':'Yashraj Abhay Gaikwad','title':'CAMP 2027 | Catchment runoff modeling for monsoon flood early warning'})
doc.subset_fonts()
doc.save(ROOT/'CAMP 2027 Poster - Final.pdf',garbage=4,deflate=True)
p.get_pixmap(matrix=pdf.Matrix(.5,.5)).save(ROOT/'CAMP-preview.png')
