from pathlib import Path
import pymupdf as p,json
D=Path(__file__).resolve().parent
doc=p.open();s=json.loads((D/'scores.json').read_text())
navy=(.045,.16,.25);green=(0,.35,.36)
def text(x,y,v,n=11,b=False,c=navy):
 font='hebo' if b else 'helv'
 assert x+p.get_text_length(v,fontname=font,fontsize=n)<585,v
 a.insert_text((x,y),v,fontname=font,fontsize=n,color=c)
def page(title):
 global a,y
 a=doc.new_page(width=595,height=842);text(36,40,'CAMP 2027     /     EXPLORATORY TESTS                                    YASHRAJ GAiKWAD'.upper(),10,True,green)
 text(36,86,title,23,True);a.draw_line((36,104),(558,104),color=green)
 text(36,816,'Monsoon runoff and river stage     /     Research use only',10);text(530,816,str(len(doc))+' / 2',10,True)
 y=137
def para(title,msg):
 global y
 text(36,y,title,14,True,green);y+=21
 row=''
 for w in msg.split():
  if p.get_text_length(row+' '+w,fontsize=11.5)>517:
   text(36,y,row,11.5);y+=16;row=''
  row=(row+' '+w).strip()
 text(36,y,row,11.5);y+=32
def table(rows,x):
 global y
 for i,row in enumerate(rows):
  if not i%2:a.draw_rect((34,y-15,559,y+7),fill=(.91,.96,.96),color=None)
  for j,v in zip(x,row):text(j,y,str(v),10.5,i==0)
  y+=23
 y+=10
page('Does a water budget improve runoff forecasts?')
para('1   /   Daily water accounting','I trained a model with two water stores. It splits incoming rain between them and accounts for water released, lost or retained. Each 14-day window starts with estimated storage at the end of day one. The forecast draws from what remains, without knowing tomorrow’s rain.')
para('Same five gauges and 18 events','The table compares average absolute errors in mm/day. Peak error uses the day the observed flow peaked. Hits and false highs cover 1,913 test days. The last row is the new three-run ensemble.')
rows=[['Model','Event error','Peak error','Hits / 35','False highs','Starts / 18']]
for label,k in [('Persistence','persistence'),('GRU','gru'),('Soft penalty','penalty'),('Two stores','mean')]:
 v=s['daily'][k];rows.append([label,format(v[1],'.2f'),format(v[2],'.2f'),v[3],v[4],v[5]])
table(rows,[40,160,244,329,400,490])
para('Why fewer false highs are misleading','The new model missed 34 of 35 high days. It rarely predicted high flow at all. Average peak error rose from 19.83 to 28.37 mm/day. All three individual runs also had higher peak error than the original GRU.')
para('What is conserved?','The largest arithmetic imbalance across the test windows and three seeds was below 0.00014 mm. This checks the model’s bookkeeping. The initial stores are estimates, the windows reset, and actual catchment storage and losses were not independently measured. This is a custom daily model, not a full MC-LSTM.')
para('How closely does this match the original idea?','The daily test adds explicit water accounting. The separate hourly experiment on page 2 adds upstream information and warning levels. Neither test demonstrates an integrated hourly mass-conserving system or consistently better peaks.')
para('Data and limits','CAMELS-IND v2.2, doi:10.5281/zenodo.14999580. Training 1980-2009, validation 2010-2014 and previously examined test monsoons 2015-2018. These results are exploratory.')
print(y)
page('Can we anticipate a river-level crossing?')
para('2   /   Forecasts one and six hours ahead','The model reads 12 hours of local and upstream river levels plus newly reported local rain, generally measured every three hours. Dibrugarh feeds the Neamatighat model. Pulikukku on a tributary feeds the Bantwal model. A separate GRU predicts the change in river level for each site and horizon.')
para('Average absolute error in centimetres | lower is better','Persistence repeats the latest level. Ridge is a linear model. All three forecasts use the same eligible times within each row. Each GRU result averages three runs.')
rows=[['Site','Lead','Hours','Persistence','Ridge','GRU']]
for i in range(0,24,6):
 v=s['hourly'][i:i+6];site,lead=v[0][0].split('_');rows.append([site,lead,v[0][2],*[format(r[3]*100,'.2f') for r in v[::2]]])
table(rows,[40,168,237,311,416,503])
para('3   /   Neamatighat danger level: 85.54 m','The six-hour GRU forecast was above the danger level at two of three upward crossings. It missed 25 June 2025 and caught 29 June and 19 July 2026. It also produced 16 false-high hours. These are forecast hours, not 16 separate flood events. At the lower 84.54 m warning level, it caught just 1 of 11 eligible fresh crossings.')
para('Why two out of three is fragile','At six hours, persistence and ridge each caught zero of those three danger crossings. The individual GRU runs caught 3, 0 and 3. The ensemble cleared the threshold by only about 1 and 4 cm on the two hits. At one hour it missed both scorable danger crossings. A nominal six-hour horizon is not a verified public warning lead time.')
para('Bantwal coverage','The archive lists 8 m warning and 9 m danger. There were no danger crossings. Neither of the two observed warning crossings had the complete inputs needed for the six-hour test. The one-hour model missed the one scorable warning crossing.')
para('Sources and split','Central Water Commission observations via diagram-chasing/cwc-flood-forecasts (ODbL). Neamatighat levels checked against the CWC 2025 SOP, p. 12. June-September records only. Train through August 2024, validate September 2024, test 2025-2026. Missing inputs limit coverage. The archive may include revised readings.')
print(y)
doc.save(D/'CAMP-experiment-report.pdf',deflate=True)
for i,a in enumerate(doc):a.get_pixmap(matrix=p.Matrix(.55,.55)).save(str(D/f'proof{i}.png'))

