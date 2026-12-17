"""Render the saved native graph; no network layout or clustering is recomputed."""
from pathlib import Path
import csv,math,json
from PIL import Image,ImageDraw,ImageFont,__version__
R=Path(__file__).resolve().parent.parent
nodes=list(csv.DictReader((R/'analysis/vosviewer/pilot_author_keywords_map.txt').open(encoding='utf-8-sig'),delimiter='\t'))
print('Pillow',__version__)
W,H=2600,1400
im=Image.new('RGB',(W,H),'white');draw=ImageDraw.Draw(im)
fontpath='/System/Library/Fonts/Supplemental/Times New Roman.ttf'
try:font=ImageFont.truetype(fontpath,40);small=ImageFont.truetype(fontpath,34)
except OSError:font=ImageFont.truetype('DejaVuSerif.ttf',40);small=ImageFont.truetype('DejaVuSerif.ttf',34)
xs=[float(n['x']) for n in nodes];ys=[float(n['y']) for n in nodes]
scale=min((W-500)/(max(xs)-min(xs)),(H-420)/(max(ys)-min(ys)))
xc=(min(xs)+max(xs))/2;yc=(min(ys)+max(ys))/2
coords={n['id']:(W/2+(float(n['x'])-xc)*scale,(H-120)/2-(float(n['y'])-yc)*scale) for n in nodes}
edges=[]
for line in (R/'analysis/vosviewer/pilot_author_keywords_network.txt').read_text(encoding='utf-8-sig').splitlines():
 a,b,w=line.split('\t');edges.append((a,b,float(w)))
layer=Image.new('RGBA',(W,H),(255,255,255,0));ld=ImageDraw.Draw(layer)
for a,b,w in edges:ld.line([coords[a],coords[b]],fill=(92,103,116,22),width=1)
im=Image.alpha_composite(im.convert('RGBA'),layer).convert('RGB');draw=ImageDraw.Draw(im)
colors=['#B54343','#25824C','#305CA8','#A47814','#8C48A3','#188B97','#A54D88','#6B7241','#A85C26','#5F5AA4','#4B7580']
for n in sorted(nodes,key=lambda n:float(n['weight<Occurrences>'])):
 x,y=coords[n['id']];r=2.3*math.sqrt(float(n['weight<Occurrences>']));c=colors[int(n['cluster'])-1]
 draw.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='white',width=2)
# Label the largest two items in every cluster and ten additional high-frequency nodes.
selected={n['id'] for cl in range(1,12) for n in sorted([x for x in nodes if int(x['cluster'])==cl],key=lambda x:-float(x['weight<Occurrences>']))[:2]}
selected.update(n['id'] for n in sorted(nodes,key=lambda n:-float(n['weight<Occurrences>']))[:10])
selected.update(n['id'] for n in nodes if n['label'] in ['data sovereignty','data ownership','nagoya protocol'])
occupied=[]
for n in sorted([n for n in nodes if n['id'] in selected],key=lambda n:-float(n['weight<Occurrences>'])):
 x,y=coords[n['id']];label=n['label'];bb=draw.textbbox((0,0),label,font=font);tw=bb[2];th=bb[3]-bb[1]+10
 candidates=[]
 for dist in [24,65,110,165,225,300]:
  for dx,dy in [(1,0),(-1,0),(0,-1),(0,1),(1,-1),(-1,1),(-1,-1),(1,1)]:
   lx=max(10,min(W-tw-10,x+dx*dist-(tw if dx<0 else tw/2 if dx==0 else 0)));ly=max(10,min(H-190-th,y+dy*dist-th/2));box=(lx-5,ly-4,lx+tw+5,ly+th+4)
   overlap=sum(max(0,min(box[2],b[2])-max(box[0],b[0]))*max(0,min(box[3],b[3])-max(box[1],b[1])) for b in occupied)
   candidates.append((overlap*100+dist,box,lx,ly))
 _,box,lx,ly=min(candidates,key=lambda c:c[0]);occupied.append(box)
 draw.line((x,y,lx+tw/2,ly+th/2),fill='#8B8B8B',width=1);draw.rectangle(box,fill='white');draw.text((lx,ly-bb[1]),label,fill='#151515',font=font)
for i,c in enumerate(colors):
 x=180+(i%6)*390;y=H-150+(i//6)*65
 draw.rectangle((x,y,x+29,y+29),fill=c);draw.text((x+40,y-5),f'Cluster {i+1}',font=small,fill='#222222')
output=R/'analysis/vosviewer-search-map.png';im.save(output,dpi=(400,400))
print(json.dumps({'nodes':len(nodes),'links':len(edges),'labelled_nodes':len(selected),'output':str(output)}))
