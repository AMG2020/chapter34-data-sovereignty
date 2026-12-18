"""Build the chapter from the public Markdown source using python-docx."""
from pathlib import Path
import re
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
ROOT=Path(__file__).resolve().parent.parent

def link(p,text,url):
 rel=p.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
 h=OxmlElement('w:hyperlink');h.set(qn('r:id'),rel);r=OxmlElement('w:r');pr=OxmlElement('w:rPr');color=OxmlElement('w:color');color.set(qn('w:val'),'1F4E79');pr.append(color);r.append(pr);t=OxmlElement('w:t');t.text=text;r.append(t);h.append(r);p._p.append(h)
def text(p,s):
 pos=0
 for m in re.finditer(r'https://[^\s]+',s):
  p.add_run(s[pos:m.start()]);url=m.group().rstrip('.;,');link(p,url,url);trail=m.group()[len(url):];p.add_run(trail);pos=m.end()
 p.add_run(s[pos:])
def main():
 d=Document();s=d.sections[0];s.page_width=Inches(8.27014);s.page_height=Inches(11.69028);s.left_margin=s.right_margin=Inches(.85);s.top_margin=s.bottom_margin=Inches(.78);s.header_distance=s.footer_distance=Inches(.32)
 for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Caption','List Bullet']:
  st=d.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor.from_string('000000')
  fonts=st.element.get_or_add_rPr().rFonts
  if fonts is not None:
   for a in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
    if qn('w:'+a) in fonts.attrib:del fonts.attrib[qn('w:'+a)]
 n=d.styles['Normal'];n.font.size=Pt(12);n.paragraph_format.line_spacing=1.08;n.paragraph_format.space_after=Pt(6)
 for name,size,bef,aft in [('Title',19,0,10),('Subtitle',12,0,6),('Heading 1',14,12,6),('Heading 2',12,9,5),('Caption',10,5,5)]:
  st=d.styles[name];st.font.size=Pt(size);st.font.bold=name!='Subtitle';st.font.italic=False;st.paragraph_format.space_before=Pt(bef);st.paragraph_format.space_after=Pt(aft);st.paragraph_format.keep_with_next=True
 for e in d.styles['Title'].element.xpath('./w:pPr/w:pBdr'):e.getparent().remove(e)
 p=d.add_paragraph('Chapter 34','Subtitle')
 header=s.header.paragraphs[0];header.text='Chapter 34';header.runs[0].font.name='Times New Roman';header.runs[0].font.size=Pt(9)
 f=s.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER
 fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld)
 lines=(ROOT/'manuscript/chapter34.md').read_text().splitlines();i=0;refs=False
 while i<len(lines):
  line=lines[i].strip()
  if not line:i+=1;continue
  if line.startswith(':::box '):
   title=line[7:];t=d.add_table(rows=1,cols=1);t.alignment=WD_TABLE_ALIGNMENT.CENTER;c=t.cell(0,0);p=c.paragraphs[0];p.add_run(title).bold=True;p.paragraph_format.space_after=Pt(5);i+=1
   while i<len(lines) and lines[i].strip()!=':::':
    tx=lines[i].strip()
    if tx:
     p=c.add_paragraph(style='List Bullet' if tx.startswith('- ') else 'Normal');text(p,tx[2:] if tx.startswith('- ') else tx);p.paragraph_format.space_after=Pt(4)
     for run in p.runs:run.font.name='Times New Roman';run.font.size=Pt(10.5)
    i+=1
   borders=OxmlElement('w:tblBorders')
   for side in ['top','left','bottom','right']:
    e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'8');e.set(qn('w:color'),'183247');borders.append(e)
   t._tbl.tblPr.append(borders);t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'));i+=1;continue
  if line.startswith('- '):
   p=d.add_paragraph(style='List Bullet');text(p,line[2:]);i+=1;continue
  if line.startswith('# '):d.add_paragraph(line[2:],'Title');i+=1;continue
  if line.startswith('## '):
   title=line[3:];d.add_paragraph(title,'Heading 1');refs=title=='References';i+=1;continue
  if line.startswith('### '):d.add_paragraph(line[4:],'Heading 2');i+=1;continue
  image=re.fullmatch(r'!\[([^]]*)\]\(([^)]+)\)',line)
  if image:
   p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
   p.add_run().add_picture(str((ROOT/'manuscript'/image.group(2)).resolve()),width=Inches(5.5 if any(x in image.group(2) for x in ['architecture','decision-flow']) else 6.57));i+=1;continue
  if line.startswith('Figure 34.'):
   p=d.add_paragraph(line,'Caption');p.paragraph_format.keep_with_next=False;i+=1;continue
  if line.startswith('|'):
   rows=[]
   while i<len(lines) and lines[i].strip().startswith('|'):
    vals=[v.strip() for v in lines[i].strip().strip('|').split('|')]
    if not all(re.fullmatch(r'[-: ]+',v) for v in vals):rows.append(vals)
    i+=1
   j=i
   while j<len(lines) and not lines[j].strip():j+=1
   cap=lines[j].strip() if j<len(lines) and re.match(r'Table 34\.\d+\.',lines[j].strip()) else None
   if cap:
    p=d.add_paragraph(cap,'Caption');i=j+1
   t=d.add_table(rows=0,cols=len(rows[0]));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
   width=(s.page_width-s.left_margin-s.right_margin)/914400
   ratios=[.24,.35,.41] if len(rows[0])==3 else [1/len(rows[0])]*len(rows[0])
   for col,ratio in zip(t.columns,ratios):col.width=Inches(width*ratio)
   for ri,row in enumerate(rows):
    cells=t.add_row().cells
    for ci,(c,tx) in enumerate(zip(cells,row)):
     c.width=Inches(width*ratios[ci]);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.TOP
     p=c.paragraphs[0];p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(4);p.paragraph_format.line_spacing=1.0
     r=p.add_run(tx);r.font.name='Times New Roman';r.font.size=Pt(10.5);r.bold=ri==0
     if ri==0:
      sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'183247');r.font.color.rgb=RGBColor(255,255,255);c._tc.get_or_add_tcPr().append(sh)
     tcpr=c._tc.get_or_add_tcPr();mar=OxmlElement('w:tcMar')
     for side in ['left','right']:
      el=OxmlElement('w:'+side);el.set(qn('w:w'),'80');el.set(qn('w:type'),'dxa');mar.append(el)
     tcpr.append(mar)
    trpr=t.rows[-1]._tr.get_or_add_trPr();nosplit=OxmlElement('w:cantSplit');trpr.append(nosplit)
    if ri==0:
     rep=OxmlElement('w:tblHeader');trpr.append(rep)
     for c in cells:c.paragraphs[0].paragraph_format.keep_with_next=True
   borders=OxmlElement('w:tblBorders')
   for side in ['top','left','bottom','right','insideH','insideV']:
    e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
   t._tbl.tblPr.append(borders)
   continue
  p=d.add_paragraph();text(p,line)
  if refs:
   p.paragraph_format.left_indent=Inches(.22);p.paragraph_format.first_line_indent=Inches(-.22);p.paragraph_format.space_after=Pt(7)
   for r in p.runs:r.font.size=Pt(10.5)
  if line.startswith('Keywords:'):
   for r in p.runs:r.italic=True;r.font.size=Pt(11)
  if line.startswith('Attlee Gamundani'):
   p.paragraph_format.space_after=Pt(12)
   for r in p.runs:r.font.size=Pt(11)
  i+=1
 d.core_properties.title='From Data Ownership to Data Sovereignty in Digital Agriculture and Agri-Omics: A Multilevel Governance Framework';d.core_properties.author='Attlee Gamundani; Nyarai Gamundani; Mercy Chitauro; Thinah Moyo; Fungai Bhunu Shava; Maria Kanyama';d.core_properties.subject='Structured critical review of agricultural data governance';d.core_properties.comments=''
 out=ROOT/'manuscript/chapter34.docx';d.save(out);print(out)
if __name__=='__main__':main()
