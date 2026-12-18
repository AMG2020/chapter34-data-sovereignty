"""Rebuild original analytical diagrams as editable vectors; no observed data invented."""
from pathlib import Path
import os,sys,math
if os.environ.get('CH34_VENDOR'):sys.path.insert(0,os.environ['CH34_VENDOR'])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch,Polygon,Rectangle
from matplotlib import font_manager
R=Path(__file__).resolve().parent.parent;OUT=R/'figures';OUT.mkdir(exist_ok=True)
fp=Path('/System/Library/Fonts/Supplemental/Times New Roman.ttf')
if fp.exists():font_manager.fontManager.addfont(str(fp))
plt.rcParams.update({'font.family':'Times New Roman' if fp.exists() else 'DejaVu Serif','font.size':8.4,'svg.fonttype':'none','pdf.fonttype':42})
NAVY='#183247';TEAL='#075A60';BURGUNDY='#76243C';CHARCOAL='#343A40'
def canvas(w,h):
 f=plt.figure(figsize=(w,h));a=f.add_axes([0,0,1,1]);a.set(xlim=(0,w),ylim=(0,h));a.axis('off');return f,a
def box(a,x,y,w,h,txt,color=NAVY,solid=False,style='round',size=8.4,ls='-'):
 p=FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.015,rounding_size=0.045' if style=='round' else 'square,pad=0.015',facecolor=color if solid else 'white',edgecolor=color,lw=1.2,linestyle=ls);a.add_patch(p);a.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=size,color='white' if solid else color,linespacing=1.12)
def arrow(a,p,q,color=NAVY,ls='-',rad=0):
 a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=8,lw=1.05,color=color,linestyle=ls,connectionstyle=f'arc3,rad={rad}',shrinkA=2,shrinkB=2))
def diamond(a,cx,cy,w,h,txt,size=8.4):
 a.add_patch(Polygon([(cx-w/2,cy),(cx,cy+h/2),(cx+w/2,cy),(cx,cy-h/2)],closed=True,facecolor='white',edgecolor=NAVY,lw=1.2));a.text(cx,cy,txt,ha='center',va='center',fontsize=size,color=NAVY,linespacing=1.05)
def save(f,name):
 for e in ['svg','pdf','png']:f.savefig(OUT/(name+'.'+e),dpi=400,facecolor='white')
 plt.close(f)
def chain():
 f,a=canvas(7.4,3.7);x0=.85;step=1.08;w=.96
 objects=['Biological\nsample','Sequence /\nannotation','Phenotype /\nenvironment','Community\nknowledge','Model /\nprediction','Service /\ntransfer']
 legal=['Resource /\naccess duties','DSI rules;\nnational ABS','Privacy /\nlinkage rules','Collective\nauthority','Training /\nderived uses','Recipient /\ntransfer duties']
 tech=['Sample ID;\ncollection log','Accession;\nversion ID','Linkage log;\nprecision filter','Restricted\nmetadata','Model lineage;\nuse register','Access log;\nexport test']
 gates=['Collect?','Deposit?','Link?','Mandate?','Train?','Transfer?']
 for y,txt in [(2.85,'Object'),(1.98,'Legal /\npolicy'),(1.13,'Technical\ncontrol'),(.35,'Decision\ngate')]:a.text(.08,y,txt,ha='left',va='center',fontsize=10,color=NAVY,fontweight='bold')
 for i in range(6):
  x=x0+i*step;box(a,x,2.57,w,.58,objects[i],solid=True,size=10)
  if i<5:arrow(a,(x+w,2.86),(x+step,2.86))
  box(a,x,1.66,w,.63,legal[i],color=CHARCOAL,style='square',size=10)
  box(a,x,.81,w,.63,tech[i],color=TEAL,size=10,ls='--')
  diamond(a,x+w/2,.35,w,.48,gates[i],size=10)
 a.text(3.7,3.46,'Trace transformations and the authority for each use',ha='center',fontsize=11,color=NAVY,fontweight='bold')
 save(f,'agriomics-governance-chain')
def architecture():
 f,a=canvas(5.5,4.55)
 levels=[('Farmer / household','Access, understand, contest'),('Cooperative / intermediary','Negotiate, steward, deliver'),('Community','Represent collective authority'),('National institutions','Regulate, fund, enforce'),('Transnational arrangements','Coordinate cross-border duties')]
 for i,(name,role) in enumerate(levels):
  y=.72+i*.65;box(a,.4,y,2.0,.49,name+'\n'+role,color=NAVY if i%2==0 else CHARCOAL,style='round' if i%2==0 else 'square',ls='-' if i%2==0 else '--',size=8.2)
 arrow(a,(.18,.75),(.18,3.85),BURGUNDY);a.text(.07,2.3,'Representation / mandates / grievances',rotation=90,ha='center',va='center',color=BURGUNDY,fontsize=8)
 arrow(a,(2.58,3.85),(2.58,.75),TEAL,ls='--');a.text(2.67,2.3,'Rules / metadata / benefits / oversight',rotation=90,ha='center',va='center',color=TEAL,fontsize=8)
 cx,cy=4.18,2.3;rx,ry=.78,1.18;pts=[]
 labels=['Identify object\nand purpose','Verify\nrepresentation','Determine\nauthority','Assign controls\nand duties','Verify access,\nbenefits, remedy']
 for i,txt in enumerate(labels):
  ang=math.radians(90-i*72);x=cx+rx*math.cos(ang);y=cy+ry*math.sin(ang);x+=.10 if i==2 else (-.10 if i==3 else 0);pts.append((x,y));box(a,x-.44,y-.24,.88,.48,txt,color=TEAL,size=8.2)
 for i,p in enumerate(pts):
  q=pts[(i+1)%5];dx=q[0]-p[0];dy=q[1]-p[1];t=min(.455/abs(dx) if dx else 999,.255/abs(dy) if dy else 999);arrow(a,(p[0]+dx*t,p[1]+dy*t),(q[0]-dx*t,q[1]-dy*t),TEAL,rad=.13)
 a.text(cx,cy,'Reassess\neach use',ha='center',va='center',color=NAVY,fontsize=8.2,fontweight='bold')
 a.text(1.43,4.15,'Five interacting locations of authority',ha='center',color=NAVY,fontsize=9,fontweight='bold');a.text(4.16,4.15,'Recurring decision lifecycle',ha='center',color=NAVY,fontsize=9,fontweight='bold')
 a.text(2.75,.3,'Equal-width levels express distinct authority, not a hierarchy.\nDecisions and responsibilities also connect laterally.',ha='center',color=CHARCOAL,fontsize=8)
 save(f,'accountable-sovereignty-architecture')
def scenario():
 f,a=canvas(5.5,6.05);cx=1.65;right=3.85;rw=1.4
 box(a,.48,5.42,2.34,.43,'Crop collection → genomic records',solid=True,size=8.4)
 ys=[4.66,3.42,2.18,1.08];texts=['Authority, permit,\nconsent and mandate\ndocumented?','Sensitive knowledge\nor precise locations\nin proposed release?','Commercial use\nwithin approved\npurpose and terms?','Access, benefits,\nremedy duties\nready to verify?']
 for y,txt in zip(ys,texts):diamond(a,cx,y,2.6,.92,txt)
 arrow(a,(cx,5.42),(cx,5.12))
 for up,down,txt in [(4.2,3.88,'Yes'),(2.96,2.64,'No sensitive detail'),(1.72,1.54,'Yes')]:arrow(a,(cx,up),(cx,down));a.text(cx+.09,(up+down)/2,txt,va='center',fontsize=8,color=TEAL)
 branches=[(4.66,'No / unclear','HOLD\nObtain missing\nclearance',BURGUNDY),(3.42,'Yes','REDACT / RESTRICT\nMinimise disclosure;\nre-check the release',TEAL),(2.18,'No / unclear','ESCALATE\nABS office and\nrights holders',BURGUNDY),(1.08,'No','HOLD\nAssign parties and\nresolve delivery gaps',BURGUNDY)]
 for y,lab,txt,c in branches:
  box(a,right,y-.3,rw,.6,txt,color=c,style='square' if c==BURGUNDY else 'round',size=8.2);arrow(a,(2.95,y),(right,y),c,ls='--' if c==BURGUNDY else '-');a.text(3.4,y+.1,lab,ha='center',fontsize=8,color=c)
 box(a,.48,.06,2.34,.4,'GO: release / transfer as approved',color=TEAL,size=8.4);arrow(a,(cx,.62),(cx,.46),TEAL);a.text(cx+.09,.54,'Yes',va='center',fontsize=8,color=TEAL)
 a.text(2.75,5.99,'A changed purpose requires a new decision.',ha='center',va='top',fontsize=8.2,color=CHARCOAL)
 save(f,'crop-genomics-decision-flow')
if __name__=='__main__':chain();architecture();scenario();print('Created three vector figure sets')
