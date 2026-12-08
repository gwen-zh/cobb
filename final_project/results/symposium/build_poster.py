"""Lay out the COBB2035 poster, sharing positions between print and editable versions."""
from pathlib import Path
import json
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
from lxml import etree
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPM
from pypdf import PdfReader, PdfWriter, Transformation
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN, MSO_AUTO_SIZE
from pptx.dml.color import RGBColor

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
BUILD = ROOT / 'build'
OUT = ROOT
for d in [BUILD, OUT]:
    d.mkdir(parents=True, exist_ok=True)
STEM='COBB2035_Symposium_Poster'
W,H=1200,1400
S=2.16  # PDF points per layout unit (36 x 42 inches)
BLUE='#1F4E98'
RED='#AD233C'
INK='#14283D'
MUTED='#3C5368'
GRID='#B9C8D9'
TEAL='#0C746C'
ORANGE='#A95319'
WHITE='#FFFFFF'
PALE='#F0F4F8'
FONT='Avenir Next'
fonts={'body':('Avenir Next',7), 'strong':('Avenir Next',0), 'medium':('Avenir Next',5),
       'head':('HelveticaNeue',1), 'plain':('HelveticaNeue',0)}
for key, (fam, idx) in fonts.items():
    pdfmetrics.registerFont(TTFont(key, f'/System/Library/Fonts/{fam}.ttc', subfontIndex=idx))

def ppt_units(v): return Inches(v*36/W)
def col(h): return RGBColor.from_string(h[1:])
def sw(s, f, z): return pdfmetrics.stringWidth(s,f,z)
def wrap(s,w,z,f):
    lines=[]
    for p in s.split('\n'):
        parts=[]
        for word in p.split():
            if parts and sw(' '.join(parts+[word]),f,z)>w:
                lines.append(' '.join(parts))
                parts=[]
            parts.append(word)
        lines.append(' '.join(parts))
    return lines

class Poster:
    def __init__(self):
        self.cv=Canvas(str(BUILD/'poster-type.pdf'),pagesize=(W*S,H*S), pageCompression=1)
        self.slide_deck=Presentation()
        self.slide_deck.slide_width=Inches(36)
        self.slide_deck.slide_height=Inches(42)
        self.slide=self.slide_deck.slides.add_slide(self.slide_deck.slide_layouts[6])
        self.overlay=[]
        self.links=[]
        self.svg_images=[]
        self.text_boxes=[]
        self.vector_boxes=[]
    def rect(self,x,y,w,h,fill=None,stroke=None,rad=0,lw=0.85,dash=False):
        c=self.cv
        c.saveState()
        if fill: c.setFillColor(HexColor(fill))
        if stroke: c.setStrokeColor(HexColor(stroke))
        c.setLineWidth(lw*S)
        if dash: c.setDash(3.5*S,3*S)
        if rad:
            c.roundRect(x*S,(H-y-h)*S,w*S,h*S,rad*S,stroke=bool(stroke),fill=bool(fill))
        else:
            c.rect(x*S,(H-y-h)*S,w*S,h*S,stroke=bool(stroke),fill=bool(fill))
        c.restoreState()
        typ= MSO_SHAPE.ROUNDED_RECTANGLE if rad else MSO_SHAPE.RECTANGLE
        sp=self.slide.shapes.add_shape(typ,ppt_units(x),ppt_units(y),ppt_units(w),ppt_units(h))
        if rad: sp.adjustments[0]=rad/min(w,h)
        if fill: sp.fill.solid();sp.fill.fore_color.rgb=col(fill)
        else: sp.fill.background()
        if stroke:
            sp.line.color.rgb=col(stroke);sp.line.width=Pt(lw*S)
            if dash: sp.line.dash_style=MSO_LINE_DASH_STYLE.DASH
        else: sp.line.fill.background()
        return sp
    def line(self,x1,y1,x2,y2,color=GRID,lw=.7,dash=False):
        c=self.cv;c.saveState();c.setLineWidth(lw*S);c.setStrokeColor(HexColor(color))
        if dash: c.setDash(4*S,3*S)
        c.line(x1*S,(H-y1)*S,x2*S,(H-y2)*S);c.restoreState()
        sp=self.slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,ppt_units(x1),ppt_units(y1),ppt_units(x2),ppt_units(y2))
        sp.line.width=Pt(lw*S);sp.line.color.rgb=col(color)
        if dash:sp.line.dash_style=MSO_LINE_DASH_STYLE.DASH
    def text(self,s,x,y,w,z=13,*,font='body',color=INK,align='left',leading=None,pre=False,link=None,citation=None):
        # y is the top of the cap height, with manual wrapping shared by the two outputs.
        lines=s.split('\n') if pre else wrap(s,w,z,font)
        advance=leading if leading else z*1.24
        cite_size = .64*z
        cite_gap = .07*z
        cite_width = cite_gap + sw(citation,font,cite_size) if citation else 0
        widths = [sw(line,font,z) for line in lines]
        widths[-1] += cite_width
        for line,width in zip(lines,widths):
            if width>w+.8: raise ValueError(f'Type exceeds width: {line!r} = {width:.1f}, box {w:.1f}')
        c=self.cv;c.setFont(font,z*S);c.setFillColor(HexColor(color))
        for ii,(line,width) in enumerate(zip(lines,widths)):
            yy=y+ii*advance
            start=x if align=='left' else (x+(w-width)/2 if align=='center' else x+w-width)
            c.drawString(start*S,(H-yy-.739*z)*S,line)
            if citation and ii==len(lines)-1:
                c.setFont(font,cite_size*S)
                cite_x = start + sw(line,font,z) + cite_gap
                c.drawString(cite_x*S,(H-yy-.399*z)*S,citation)
            self.text_boxes.append((line,start,yy,start+width,yy+z))
        # Per-paragraph custom breaks prevent reflow across platforms.
        sp=self.slide.shapes.add_textbox(ppt_units(x),ppt_units(y-z*.235),ppt_units(w+0.6),ppt_units(len(lines)*advance+z*.48))
        sp.name=s.replace('\n',' ')[:140]
        tf=sp.text_frame
        tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
        tf.auto_size=MSO_AUTO_SIZE.NONE;tf.word_wrap=False;tf.vertical_anchor=MSO_ANCHOR.TOP
        for n,line in enumerate(lines):
            p=tf.paragraphs[0] if n==0 else tf.add_paragraph()
            p.alignment={'left':PP_ALIGN.LEFT,'center':PP_ALIGN.CENTER,'right':PP_ALIGN.RIGHT}[align]
            p.space_after=Pt(0);p.space_before=Pt(0);p.line_spacing=Pt(advance*S)
            run=p.add_run();run.text=line;f=run.font;f.size=Pt(z*S)
            f.name='Arial'
            f.bold=font in ('head','strong');f.color.rgb=col(color)
            if citation and n==len(lines)-1:
                mark=p.add_run();mark.text='\u2009'+citation
                mark.font.name='Arial'
                mark.font.size=Pt(cite_size*S)
                mark.font.color.rgb=col(color)
                mark._r.get_or_add_rPr().set('baseline','53125')
        if link:sp.click_action.hyperlink.address=link
        if link:self.links.append((link,x,y,w,(len(lines)-1)*advance+z))
        return y+(len(lines)-1)*advance+z
    def image(self,path,x,y,w,h,label='',*,left=False):
        path=Path(path)
        with Image.open(path) as im: realw,realh=im.size
        fac=min(w/realw,h/realh); dw,dh=realw*fac,realh*fac
        xx=x if left else x+(w-dw)/2
        yy=y+(h-dh)/2
        self.cv.drawImage(str(path),xx*S,(H-yy-dh)*S,dw*S,dh*S,mask='auto')
        sp=self.slide.shapes.add_picture(str(path),ppt_units(xx),ppt_units(yy),ppt_units(dw),ppt_units(dh))
        sp.name=label or path.stem
        sp._element.nvPicPr.cNvPr.set('descr',sp.name)
        return xx,yy,dw,dh
    def vector(self,base,x,y,w,h,label=''):
        path=Path(base)
        pdf=path.with_suffix('.pdf');png=path.with_suffix('.png')
        pg=PdfReader(pdf).pages[0]; mb=pg.mediabox
        dw0,dh0=float(mb.width),float(mb.height)
        sc=min(w/dw0,h/dh0);dw,dh=dw0*sc,dh0*sc
        xx=x+(w-dw)/2;yy=y+(h-dh)/2
        self.overlay.append((pdf,sc*S,xx*S,(H-yy-dh)*S))
        self.vector_boxes.append((pdf.stem,xx,yy,xx+dw,yy+dh))
        sp=self.slide.shapes.add_picture(str(png),ppt_units(xx),ppt_units(yy),ppt_units(dw),ppt_units(dh))
        sp.name=label or path.stem
        sp._element.nvPicPr.cNvPr.set('descr',sp.name)
        if path.with_suffix('.svg').exists():
            self.svg_images.append((sp.shape_id,path.with_suffix('.svg')))
    def section(self,label,x,y,w,h,tab=218):
        self.rect(x,y,w,h,stroke=BLUE,rad=17,lw=1.05)
        self.rect(x+19,y-15.0,tab,30,fill=BLUE)
        self.text(label,x+19,y-7.5,tab,18.1,font='head',color=WHITE,align='center')
    def heading(self,s,x,y,w):
        self.text(s,x,y,w,16.3,font='head',color=RED)
    def finalize(self):
        for name,x1,y1,x2,y2 in self.vector_boxes:
            for line,tx1,ty1,tx2,ty2 in self.text_boxes:
                overlap_x=min(x2,tx2)-max(x1,tx1)
                overlap_y=min(y2,ty2)-max(y1,ty1)
                if overlap_x>1 and overlap_y>0.5:
                    raise ValueError(f'Vector {name} intersects text {line!r}: {overlap_x:.2f} x {overlap_y:.2f}')
        self.cv.showPage();self.cv.save()
        writer=PdfWriter()
        page=writer.add_page(PdfReader(BUILD/'poster-type.pdf').pages[0])
        for path,scale,x,y in self.overlay:
            pg=PdfReader(path).pages[0]
            page.merge_transformed_page(pg,Transformation().scale(scale,scale).translate(x,y),over=True)
        from pypdf.annotations import Link
        for url,x,y,w,h in self.links:
            writer.add_annotation(page_number=0, annotation=Link(
                rect=(x*S,(H-y-h)*S,(x+w)*S,(H-y)*S),url=url))
        writer.add_metadata({'/Title':TITLE,'/Author':AUTHORS,'/Subject':'COBB 2035 · Structural biology symposium poster'})
        writer.write(OUT/(STEM+'_36x42.pdf'))
        deck=self.slide_deck
        deck.core_properties.title=TITLE;deck.core_properties.author=AUTHORS
        deck.core_properties.subject='COBB 2035 · Fall 2026'
        source=BUILD/'editable-base.pptx';deck.save(source)
        # Office displays the native SVG in recent versions, with the high-resolution PNG as fallback.
        nsa='http://schemas.openxmlformats.org/drawingml/2006/main'
        nsp='http://schemas.openxmlformats.org/presentationml/2006/main'
        nsr='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
        nss='http://schemas.microsoft.com/office/drawing/2016/SVG/main'
        with ZipFile(source) as src, ZipFile(OUT/(STEM+'_editable.pptx'),'w',ZIP_DEFLATED) as target:
            sl=etree.fromstring(src.read('ppt/slides/slide1.xml'))
            for effect in sl.iter('{'+nsa+'}effectRef'):
                effect.set('idx','0')
            rel=etree.fromstring(src.read('ppt/slides/_rels/slide1.xml.rels'))
            types=etree.fromstring(src.read('[Content_Types].xml'))
            etree.SubElement(types,types.tag.replace('Types','Default'),Extension='svg',ContentType='image/svg+xml')
            for i,(ident,path) in enumerate(self.svg_images):
                rid='rIdVector'+str(i+1);name=f'chart-vector-{i+1}.svg'
                pic=next(p for p in sl.iter('{'+nsp+'}pic') if p.find('.//{'+nsp+'}cNvPr').get('id')==str(ident))
                blip=pic.find('.//{'+nsa+'}blip')
                elist=etree.SubElement(blip,'{'+nsa+'}extLst')
                ex=etree.SubElement(elist,'{'+nsa+'}ext',uri='{96DAC541-7B7A-43D3-8B79-37D633B846F1}')
                sv=etree.SubElement(ex,'{'+nss+'}svgBlip',nsmap={'asvg':nss});sv.set('{'+nsr+'}embed',rid)
                name_rel=rel.tag.rsplit('}',1)[0]+'}Relationship'
                etree.SubElement(rel,name_rel,Id=rid,Type=nsr+'/image',Target='../media/'+name)
                target.writestr('ppt/media/'+name,path.read_bytes())
            changes={'ppt/slides/slide1.xml':sl,'ppt/slides/_rels/slide1.xml.rels':rel,'[Content_Types].xml':types}
            for info in src.infolist():
                data=etree.tostring(changes[info.filename],encoding='UTF-8',xml_declaration=True,standalone=True) if info.filename in changes else src.read(info)
                target.writestr(info,data)

TITLE='Ranking mutations at unseen residue positions with sequence embeddings and wild-type structure'
AUTHORS='Yu-Hsin Chen, Ziyi Huang, and Wenxin Zhang'
PROJECT='https://github.com/gwen-zh/cobb/tree/094f1bf68b352658091015307b356cc96f9ce593/final_project'
chem=ASSETS/'chem'
analysis=ASSETS/'analysis'
methods=ASSETS/'methods'
math=ASSETS/'math'
p=Poster()
p.rect(0,0,W,H,WHITE)
p.rect(0,0,W,151,BLUE)
p.rect(0,151,W,1.6,RED)
p.image(ASSETS/'brand/cmu-brand-standards-logo.png',31,22,106,106,'Official Carnegie Mellon University square mark')
p.text('Ranking mutations at unseen residue positions\nwith sequence embeddings and wild-type structure',160,17,1007,34.5,font='head',align='center',leading=38,pre=True,color=WHITE)
p.text(AUTHORS,160,102,1007,19.6,font='medium',align='center',color=WHITE)
p.text('COBB 2035    ·    Fall 2026',160,129,1007,13.6,font='body',align='center',color=WHITE)

L,R,C=29,613,558
p.section('INTRODUCTION',L,184,C,372,228)
p.heading('A mutation has a local structural context',45,211,526)
p.text('Deep mutational scans measure how amino-acid substitutions affect a protein. With few measurements, can the wild-type fold help rank new variants?',45,236,525,13.1,leading=16.6)
p.rect(43,275,530,180,stroke='#B84654',rad=9,lw=.67,dash=True)
for x,w,t in [(48,182,'Wild-type EstA'),(235,154,'Ser158 neighborhood'),(395,172,'Gly135 neighborhood')]:
    p.text(t,x,285,w,12.0,font='strong',align='center')
fold_pos=p.image(chem/'EstA_fold.png',52,306,166,123,'WT EstA fold, ProteinGym AlphaFold2 coordinates, sites 158 and 135')
# Leaders attach to the projected coordinates of the two named Cα atoms.
fx,fy,fw,fh=fold_pos
markers=json.loads((chem/'structure_sources.json').read_text())['ribbon']['ca_markers']
for site,label,color,endx,endy in [('158','S158',TEAL,183,310),('135','G135',ORANGE,200,358)]:
    point=markers[site]
    ax,ay=fx+fw*point['x_from_left'],fy+fh*point['y_from_top']
    p.line(ax+3,ay-1,endx-4,endy+4,color,.72)
    p.text(label,endx,endy,32,9.0,font='strong',color=color)
p.image(chem/'EstA_site158.png',241,305,144,117,'Modeled Ser158 and Ser172 environment')
p.image(chem/'EstA_site135.png',416,305,132,117,'Modeled Gly135 and Ser172 environment')
p.text('Residues 32–205',48,432,182,10.9,color=MUTED,align='center')
p.text('Oγ ··· O   2.69 Å',236,432,154,11.8,font='strong',color=TEAL,align='center')
p.text('O ··· Oγ   2.77 Å',396,432,172,11.8,font='strong',color=ORANGE,align='center')
p.text('Black dashes mark O···O distances to Ser172. Both sites have RSA = 0.',46,464,524,11.3,color=MUTED)
# The site colors match the actual PyMOL carbon colors and sphere markers.
p.rect(45,482,526,19,PALE)
table_columns=[(49,77),(128,81),(213,90),(307,74),(386,86),(478,85)]
for (xx,ww),lab in zip(table_columns,['Variant','WT class','Cα contacts','Baseline','+ Geometry','Observed']):
    p.text(lab,xx,486,ww,10.7,font='strong')
for yy,data,color in [(505,['S158Q','Strand','12','94','20','9'],TEAL),(523,['G135M','Coil','14','68','2','100'],ORANGE)]:
    for j,((xx,ww),val) in enumerate(zip(table_columns,data)):
        p.text(val,xx,yy,ww,11.8,font='strong' if j==0 else 'body',color=color if j==0 else INK)
p.text('Ridge percentiles at 500 labels. Each post hoc case averages two held-out test appearances.',46,541,524,10.3,color=MUTED)
p.section('OBJECTIVES',L,587,C,137,201)
p.text('Which structural representation adds information beyond a frozen sequence model?',46,610,524,17.0,font='head',leading=19.5)
p.rect(47,666,174,39,fill='#F1F5FA',stroke=GRID,rad=4,lw=.7)
p.text('Shared baseline',51,671,166,10.0,font='medium',align='center',color=MUTED)
p.text('Substitution descriptors + ESM-2',49,689,170,10.5,font='strong',align='center')
p.line(221,685,246,685,BLUE,1.1);p.line(246,667,246,705,BLUE,1.1)
for yy,text in [(667,'Add local geometry (DSSP and contacts)'),(705,'Add frozen SaProt with wild-type 3Di')]:
    p.line(246,yy,260,yy,BLUE,1.1);p.line(257,yy-2.4,260,yy,BLUE,1.1);p.line(257,yy+2.4,260,yy,BLUE,1.1)
    p.text(text,267,yy-5,299,12.7,font='medium')

p.section('METHODS',L,755,C,612,182)
p.heading('Dataset',45,780,526)
p.text('We sampled 1,500 single mutants per assay (6,000 total) from ProteinGym v1.3.',
       45,802,527,13.6,pre=True,citation='1')
for i,(name,readout) in enumerate([('PHOT','Fluorescence'),('EstA','Thermostability'),('TrpC','Growth fitness'),('HMBS','Enzyme activity')]):
    xx=45+i*132
    p.image(chem/('target_'+name+'.png'),xx+2,820,126,97,'Predicted wild-type '+name+', assayed span')
    p.text(name,xx,919,130,14.7,font='strong',align='center')
    p.text(readout,xx,940,130,12.7,align='center',color=MUTED)
p.line(45,961,571,961)

p.heading('Input features',45,972,526)
map_x, map_width, map_size = 43, 194, 174
# Center over the plotted square, excluding the asymmetric axis-label margins.
axis_center = map_x + (map_width - map_size) / 2 + map_size * (.20 + .936) / 2
p.text('EstA Cα contact map',axis_center-map_size/2,995,map_size,12.5,font='strong',align='center')
p.vector(methods/'esta_contact_map',map_x,1008,map_width,map_size,'EstA Cα contact map, reconstructed from chain A')
p.text('Baseline D + E',243,976,325,14.4,font='strong',color=BLUE)
p.text('D',243,995,16,13.7,font='strong')
p.text('Amino-acid substitution descriptors',261,995,308,13.7,font='strong')
p.text('Wild-type and mutant identities, BLOSUM62,\nand changes in hydropathy, mass and charge.',
       261,1011,308,13.1,leading=14.8,pre=True)
p.text('E',243,1042,16,13.7,font='strong')
p.text('ESM-2 sequence embedding',261,1042,308,13.7,font='strong',citation='2')
p.text('Add S or P to the baseline',243,1062,325,14.4,font='strong',color=BLUE)
p.text('S',243,1081,16,13.7,font='strong')
p.text('Wild-type structural descriptors',261,1081,308,13.7,font='strong')
p.text('Relative solvent accessibility, secondary structure,\nand Cα neighbor count (<8 Å, |i − j| > 2).',
       261,1097,308,13.1,leading=14.8,pre=True,citation='5')
p.text('P',243,1130,16,13.7,font='strong')
p.text('SaProt structure-aware embedding',261,1130,308,13.7,font='strong')
p.text('Sequence and wild-type Foldseek 3Di.',
       261,1146,308,13.1,pre=True,citation='3,4')
p.vector(math/'site_embedding',243,1160.5,124,20.5,
         'E and P use the mutant site embedding minus its wild-type counterpart')
p.text('E and P at site i, 24 PCs each',372,1165,196,12.7,pre=True)
p.line(45,1184,571,1184)

p.heading('Models',45,1193,526)
p.text('Ridge regression, gradient-boosted trees, and MLP',
       45,1211,526,14.2,font='strong',pre=True)
p.text('Predict DMS scores separately for each assay.',45,1228,526,13.1)
p.heading('Data splits',45,1247,526)
p.vector(methods/'esta_split_occupancy',44,1262.9,355,103.5,'EstA train/test site overlap, seed 17 and 500 training labels')
split_points = (
    'Random split by variant',
    'Hold out ~25% of sites',
    'Matched test-set sizes',
    '50, 100, 250 or 500\ntraining variants',
    'Five seeds per assay',
    'Train-only PCA and tuning',
)
bullet_y = 1264
for point in split_points:
    p.text('•',405,bullet_y+1.3,8,10.8,pre=True)
    bullet_y = p.text(point,415,bullet_y,157,12.7,leading=13.6,pre=True) + 1.5

p.section('RESULTS',R,184,C,820,198)
p.heading('A   Geometry improves ranking at unseen sites',630,211,526)
p.vector(analysis/'learning_curves',632,238,518,186,'GBT performance as label budget increases under two test protocols')
p.text('At 500 labels, boosted trees rose from ρ = 0.321 to 0.403 on unseen sites. Spearman ρ measures rank agreement. Bars span ±1 SD of five four-assay means.',631,432,521,12.2,leading=14.8)
p.line(629,474,1154,474)
p.rect(622,488,540,245,stroke='#B84654',rad=9,lw=.67,dash=True)
p.heading('B   EstA accounts for the largest gain',631,501,518)
p.vector(analysis/'paired_by_assay',632,525,517,169,'Paired improvement by assay at held-out positions')
p.text('Each circle is a paired boosted-tree result at 500 labels. Gains were largest for EstA thermostability. All five EstA splits improved.',631,696,519,12.0,leading=14.5)
p.heading('C   Predicted and measured ranks in EstA',630,754,523)
p.vector(analysis/'esta_measured_vs_predicted',631,782,520,177,'Matched held-out predictions for the EstA thermostability assay')
p.text('Both boosted-tree models used 500 labels. Each plot shows the same 377 EstA variants at 42 held-out sites (seed 17). Diamonds mark medians by measured quintile.',631,965,522,11.8,leading=14.5)

p.section('DISCUSSION',R,1035,C,173,213)
p.text('Where does the gain hold up?',630,1060,526,16.2,font='head',color=RED)
p.text('At 500 labels, geometry increased mean held-out ρ by 0.082–0.101 across three regressors. Adding SaProt changed ρ by −0.009 to +0.009.',630,1087,288,12.4,leading=15.2)
p.text('The buried/exposed ordering changed with the RSA cutoff. Testing more proteins would show how far these patterns generalize.',630,1161,288,11.7,leading=14.2)
p.vector(analysis/'cutoff',923,1071,232,100,'Sensitivity of subgroup gains to the relative solvent accessibility cutoff')
p.text('Ridge, 15 matched splits across three assays. Only the test groups change.',927,1177,226,10.4,leading=13.3,color=MUTED)

p.section('REFERENCES',R,1239,C,128,213)
refs=[
('1  Notin et al. ProteinGym. NeurIPS, 2023.','https://papers.nips.cc/paper_files/paper/2023/hash/cac723e5ff29f65e3fcbb0739ae91bee-Abstract-Datasets_and_Benchmarks.html'),
('2  Lin et al. Protein structure with a language model. Science, 2023.','https://doi.org/10.1126/science.ade2574'),
('3  Su et al. SaProt. ICLR, 2024.','https://proceedings.iclr.cc/paper_files/paper/2024/file/1c42513b8895ab11fbbb5b7e8e6b6b02-Paper-Conference.pdf'),
('4  van Kempen et al. Foldseek. Nature Biotechnology, 2024.','https://doi.org/10.1038/s41587-023-01773-0'),
('5  Tien et al. Maximum allowed solvent accessibilities. PLOS ONE, 2013.','https://doi.org/10.1371/journal.pone.0080635'),
('6  Nutschel et al. Lipase A thermostability. J. Chem. Inf. Model., 2020.','https://doi.org/10.1021/acs.jcim.9b00954')]
for i,(lab,url) in enumerate(refs):
    p.text(lab,630,1264+i*15.6,425,10.5,font='medium',link=url)
# Compact URL is also printed under the code. Both resolve to the public project.
url='https://github.com/gwen-zh/cobb'
code=qr.QrCodeWidget(url)
code.qr.make()
mat=code.qr.modules
n=len(mat); border=4; u=13
qimg=Image.new('RGB',((n+border*2)*u,(n+border*2)*u),'white')
from PIL import ImageDraw
d=ImageDraw.Draw(qimg)
for yy,row in enumerate(mat):
    for xx,v in enumerate(row):
        if v:d.rectangle(((xx+border)*u,(yy+border)*u,(xx+border+1)*u-1,(yy+border+1)*u-1),fill='#14283D')
qr_file=BUILD/'project-qr.png';qimg.save(qr_file)
p.image(qr_file,1068,1257,78,78,'QR code to project repository')
p.text('Code and data',1048,1334,115,10.2,font='strong',align='center',link=url)
p.text('github.com/gwen-zh/cobb',1036,1349,128,8.8,color=MUTED,align='center',link=url)
p.text('Wild-type structures from ProteinGym v1.3. EstA measurements from Nutschel et al. [6].',29,1380,653,9.4,color=MUTED)
p.text('PyMOL structure rendering   ·   Codex assisted with code and drafting.',713,1380,458,9.4,color=MUTED,align='right')
p.finalize()
