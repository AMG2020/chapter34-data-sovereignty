"""Publication rendering of native saved VOSviewer coordinates and clusters.
No layout, clustering, source eligibility or semantic clustering is inferred here.
"""
from pathlib import Path
import csv,os,sys,math,json,collections,textwrap
if os.environ.get('CH34_VENDOR'):sys.path.insert(0,os.environ['CH34_VENDOR'])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib import font_manager
R=Path(__file__).resolve().parent.parent;D=R/'analysis/vosviewer-clean';O=R/'figures'
fp=Path('/System/Library/Fonts/Supplemental/Times New Roman.ttf')
if fp.exists():font_manager.fontManager.addfont(str(fp))
plt.rcParams.update({'font.family':'Times New Roman' if fp.exists() else 'DejaVu Serif','svg.fonttype':'none','pdf.fonttype':42})
nodes=list(csv.DictReader((D/'clean_map.txt').open(encoding='utf-8-sig'),delimiter='\t'));lookup={n['id']:n for n in nodes};edges=[]
for l in (D/'clean_network.txt').read_text(encoding='utf-8-sig').splitlines():
 a,b,w=l.split('\t');edges.append((a,b,float(w)))
coords={k:(float(n['x']),float(n['y'])) for k,n in lookup.items()};clusters=sorted({int(n['cluster']) for n in nodes});colors=['#183247','#075A60','#76243C','#343A40'];markers=['o','s','^']
f,a=plt.subplots(figsize=(7.4,5.4));f.subplots_adjust(left=.03,right=.97,top=.70,bottom=.40)
a.add_collection(LineCollection([[coords[i],coords[j]] for i,j,w in edges],colors='#343A40',alpha=.26,linewidths=.3,zorder=1))
for ci,cl in enumerate(clusters):
 ns=[n for n in nodes if int(n['cluster'])==cl];a.scatter([float(n['x']) for n in ns],[float(n['y']) for n in ns],s=[float(n['weight<Occurrences>'])*.8+4 for n in ns],color=colors[ci%4],marker=markers[ci//4],edgecolors='white',linewidths=.35,zorder=2,label=f'Cluster {cl}')
xs=[p[0] for p in coords.values()];ys=[p[1] for p in coords.values()];a.set_xlim(min(xs)-.6,max(xs)+.6);a.set_ylim(min(ys)-.5,max(ys)+.5);a.set_aspect('equal',adjustable='datalim');a.axis('off')
selected={max([n for n in nodes if int(n['cluster'])==cl],key=lambda n:float(n['weight<Occurrences>']))['id'] for cl in clusters}
selected.update(n['id'] for n in nodes if n['label'] in ['data sovereignty','data governance','data ownership','data sharing','nagoya protocol','traditional knowledge','access and benefit sharing','digital agriculture','precision agriculture','machine learning'])
placed=[]
ordered=sorted([n for n in nodes if n['id'] in selected],key=lambda n:float(n['x']))
upper=ordered[::2];lower=ordered[1::2]
for group,top in [(upper,True),(lower,False)]:
 for j,n in enumerate(group):
  x,y=coords[n['id']];col=j//2;row=j%2;xx=.1+col*.2;yy=([.90,.79] if top else [.31,.21])[row]
  txt=textwrap.fill(n['label'],width=18)
  a.annotate(txt,(x,y),xytext=(xx,yy),textcoords=f.transFigure,fontsize=9.5,ha='center',va='center',color='#111111',bbox={'facecolor':'white','edgecolor':'none','pad':1.5},arrowprops={'arrowstyle':'-','color':'#343A40','lw':.5},zorder=3,annotation_clip=False)
  placed.append({'label':n['label'],'figure_position':[xx,yy]})
f.suptitle('Cleaned author-keyword landscape',fontsize=12,fontweight='bold',y=.98,color='#183247')
handles,labels=a.get_legend_handles_labels();f.legend(handles,labels,ncol=6,loc='lower center',bbox_to_anchor=(.5,.015),frameon=False,fontsize=9.5,markerscale=.4,columnspacing=.8,handletextpad=.25)
for e in ['svg','pdf','png']:f.savefig(O/('vosviewer-landscape.'+e),dpi=400,facecolor='white')
(O/'vosviewer-rendering.json').write_text(json.dumps({'nodes':len(nodes),'links':len(edges),'clusters':len(clusters),'labels':placed,'native_coordinates_preserved':True,'native_cluster_assignments_preserved':True,'display_dimensions_inches':[7.4,5.4],'label_font_pt':9.5,'minimum_label_font_at_5_5in_width':9.5*5.5/7.4},indent=2)+'\n');print(json.dumps({'nodes':len(nodes),'links':len(edges),'clusters':len(clusters),'labels':len(selected)}))
