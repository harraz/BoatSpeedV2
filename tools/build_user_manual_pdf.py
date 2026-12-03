#!/usr/bin/env python3
"""Build the printable manual from docs/user-manual.md and its images."""
import argparse
from html import escape
from pathlib import Path
import re
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, KeepTogether

ROOT = Path(__file__).resolve().parents[1]

def build(source, output):
    font_dir = Path('/usr/share/fonts/truetype/dejavu')
    if (font_dir / 'DejaVuSans.ttf').exists():
        pdfmetrics.registerFont(TTFont('ManualSans', str(font_dir / 'DejaVuSans.ttf')))
        pdfmetrics.registerFont(TTFont('ManualSansBold', str(font_dir / 'DejaVuSans-Bold.ttf')))
        pdfmetrics.registerFontFamily('ManualSans', normal='ManualSans', bold='ManualSansBold')
        regular, bold = 'ManualSans', 'ManualSansBold'
    else:
        regular, bold = 'Helvetica', 'Helvetica-Bold'
    styles = getSampleStyleSheet()
    body = ParagraphStyle('ManualBody', fontName=regular, fontSize=9.3, leading=12.5, spaceAfter=7, textColor=colors.HexColor('#172938'))
    caption = ParagraphStyle('ManualCaption', parent=body, fontSize=7.5, leading=10, textColor=colors.HexColor('#536674'), alignment=TA_CENTER, spaceAfter=9)
    table_body = ParagraphStyle('ManualCell', parent=body, fontSize=8.3, leading=11, spaceAfter=0)
    title = ParagraphStyle('ManualTitle', parent=body, fontName=bold, fontSize=25, leading=31, spaceAfter=12)
    heading = ParagraphStyle('ManualHeading', parent=body, fontName=bold, fontSize=17, leading=22, spaceAfter=10, keepWithNext=True)
    subheading = ParagraphStyle('ManualSubheading', parent=body, fontName=bold, fontSize=11, leading=15, spaceBefore=5, spaceAfter=6, keepWithNext=True)
    def inline(value):
        value = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', value)
        value = escape(value)
        value = re.sub(r'`([^`]+)`', r'<font name="Courier">\1</font>', value)
        return re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', value)
    lines = source.read_text().splitlines()
    story = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1; continue
        if line == '<!-- pagebreak -->':
            story.append(PageBreak()); i += 1; continue
        match = re.fullmatch(r'!\[([^\]]*)\]\(([^)]+)\)', line)
        if match:
            from PIL import Image as PillowImage
            image_path = source.parent / match[2]
            with PillowImage.open(image_path) as image:
                w,h = image.size
            width = 420 if w/h < 2 else 516
            if image_path.stem == "screen-steady": width = 280
            if image_path.stem == "screen-ngz-headed": width = 390
            story.append(KeepTogether([Image(str(image_path),width=width,height=width*h/w),Spacer(1,5),Paragraph(inline(match[1]),caption)]))
            i += 1; continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                cells=[v.strip() for v in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',v.replace(' ','')) for v in cells):
                    rows.append(cells)
                i+=1
            data=[[Paragraph(inline(cell),table_body) for cell in row] for row in rows]
            widths=[165,351] if len(rows[0])==2 else [516/len(rows[0])]*len(rows[0])
            table=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e4edf1')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),0.6,colors.HexColor('#8b9ea9')),('LINEBELOW',(0,1),(-1,-1),0.3,colors.HexColor('#d5dfe4'))]))
            story.extend([table,Spacer(1,9)]); continue
        if line.startswith('# '): story.append(Paragraph(inline(line[2:]),title))
        elif line.startswith('## '): story.append(Paragraph(inline(line[3:]),heading))
        elif line.startswith('### '): story.append(Paragraph(inline(line[4:]),subheading))
        elif line.startswith('- '): story.append(Paragraph('- '+inline(line[2:]),body))
        else: story.append(Paragraph(inline(line),body))
        i+=1
    output.parent.mkdir(parents=True,exist_ok=True)
    def decorate(canvas,doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor('#b6c7d0'));canvas.line(48,756,564,756)
        canvas.setFont(regular,7.5);canvas.setFillColor(colors.HexColor('#536674'))
        canvas.drawString(48,766,'BOATSPEED V2 | USER MANUAL | PROTOTYPE')
        canvas.drawString(48,29,'December 2, 2026 | Software-rendered illustrations; sample readings')
        canvas.drawRightString(564,29,str(doc.page))
        canvas.restoreState()
    doc=SimpleDocTemplate(str(output),pagesize=letter,rightMargin=48,leftMargin=48,topMargin=48,bottomMargin=47,title='BoatSpeed v2 user manual',author='BoatSpeed v2 project')
    doc.build(story,onFirstPage=decorate,onLaterPages=decorate)
    print(output)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'docs/user-manual.md')
    parser.add_argument('--output',type=Path,default=ROOT/'output/pdf/BoatSpeed-v2-user-manual.pdf')
    args=parser.parse_args();build(args.source.resolve(),args.output.resolve())

if __name__=='__main__':main()
