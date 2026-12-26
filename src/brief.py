"""Fixed December 2026 edition. Recheck the evidence before editing the text."""

from reportlab.pdfgen.canvas import Canvas

from reportlab.lib.utils import simpleSplit

from reportlab.lib.colors import HexColor

from docx import Document

from docx.shared import Pt,RGBColor

from pathlib import Path

import pandas as pd

a=pd.read_csv('report/snapshot/tables/annual.csv')

w=a[a.region!='Ontario'].set_index('period')

o=a[a.region=='Ontario'].set_index('period')

g=pd.read_csv('report/snapshot/tables/gaps.csv')

r=pd.read_csv('report/snapshot/tables/rolling_2026.csv').tail(2)

def verify(actual,expected):

    if [round(float(x),1) for x in actual]!=expected:

        raise ValueError('Source changed. Review narrative.')

verify(g.ur_gap_pp,[.7,2.2,1.1,1.7,.6,1.3,2])

verify(w['Employment rate'],[57.8,49.7,55,56,60.1,58.9,58.2])

verify(w.Employment,[207.6,181.3,202.1,210,232.3,237.2,238.1])

verify(w.loc[[2023,2025],'Labour force'],[247.8,263.7])

verify(w.loc[[2023,2025],'Unemployment'],[15.4,25.5])

verify(w.loc[[2019,2023,2025],'Participation rate'],[61.6,64.1,64.5])

verify(w.loc[[2019,2023,2025],'Unemployment rate'],[6.2,6.2,9.7])

verify(o.loc[[2019,2020,2022,2025],'Employment rate'],[61.6,57.5,61.8,60])

verify(o.loc[[2019,2025],'Participation rate'],[65.2,65])

verify(o.loc[[2019,2025],'Unemployment rate'],[5.5,7.7])

for frame,expected in [(w,[114.7,113.7]),(o,[111,113.8])]:

    verify(frame.loc[2025,['employment_index','population_index']],expected)

verify(r['Unemployment rate'],[7.2,8.9])

verify(r.yoy_ur_pp,[-.4,.9])

pages=[

[('title','Windsor’s labour force outpaced employment growth after 2023'),

('lead','How has Windsor’s labour market changed relative to Ontario since 2019? By 2025, nearly the same share of residents in both areas were working or looking for work. The difference was how many participants had a job.'),

('plot','unemployment'),

('head','The unemployment gap widened after 2023'),

('body','The Windsor census metropolitan area (CMA) recorded a higher unemployment rate than Ontario in every year studied. In 2019, the rates were 6.2% and 5.5%, a difference of 0.7 percentage points. The gap reached 2.2 points in 2020, narrowed to 0.6 in 2023 and widened again to 2.0 in 2025, when Windsor averaged 9.7% against Ontario’s 7.7%.'),

('head','Employment recovered before the employment rate did'),

('body','In 2020, the share of Windsor residents aged 15 and over who were employed fell from 57.8% to 49.7%. That 8.1-point fall was almost twice Ontario’s 4.1-point decline. By 2022, Windsor had 210,000 employed residents, more than the 207,600 recorded in 2019. Yet its employment rate was still just 56.0%. Ontario had already edged above its 2019 rate. Windsor crossed that threshold in 2023.'),

('head','The labour force added 15,900 people. Employment rose by 5,800.'),

('body','Between 2023 and 2025, Windsor’s labour force expanded from 247,800 to 263,700. Employment rose from 232,300 to 238,100. The difference matches the rise in unemployment from 15,400 to 25,500 people. These are net changes in annual averages. The survey totals cannot tell us which individuals entered the labour force, found work or lost a job.'),

('note','PLANNING IMPLICATION         A service that tracked only employment growth would have missed 10,100 additional unemployed residents in two years. Agencies can use the unemployment count to assess potential demand, then check how many residents actually seek assistance.')],

[('title','Participation drew closer to Ontario’s level'),

('lead','In 2019, Windsor’s participation rate trailed Ontario’s by 3.6 percentage points. By 2025, that difference had narrowed to half a point, yet the employment rate still lagged by 1.8 points.'),

('plot','rates'),

('head','Why the two rates moved apart'),

('body','Between 2023 and 2025, Windsor’s participation rate rose from 64.1% to 64.5%, while the employment rate fell from 60.1% to 58.2%. More residents participated as a share of the population, but a smaller share of participants held jobs. This combination pushed the unemployment rate higher.'),

('body','The starting year matters. Over the full 2019–2025 period, Windsor employment grew 14.7%, slightly ahead of the 13.7% increase in its population aged 15 and over. In Ontario, employment grew 11.0% while that population grew 13.8%. Windsor’s recent slowdown erased much of its earlier gain.'),

('head','What employment services can check'),

('body','Local agencies can compare the number of new clients with placements and time to first job. If waits lengthen, compare vacancies and applicant qualifications by occupation before expanding training. The regional totals alone cannot establish whether employers lack qualified applicants or whether too few positions are available.'),

('note','2026 UPDATE    |    September–November unemployment averaged 8.9% in Windsor and 7.2% in Ontario. Compared with the same three months in 2025, Windsor rose 0.9 points and Ontario fell 0.4. These seasonally adjusted estimates reinforce the case for tracking placement outcomes alongside participation.'),

('small','Statistics Canada, Labour Force Survey. Annual tables 14-10-0461-01 and 14-10-0327-01 cover all genders aged 15+. Ontario includes Windsor CMA, which extends beyond the city and uses consistent 2021 boundaries. Employment counts people by residence. Unemployment uses the labour force as its denominator. Participation and employment rates use the population aged 15+.'),

('small','Table 14-10-0459-01 provides rolling three-month averages. Adjacent windows overlap. Estimates may be revised and local samples are smaller. Differences are descriptive and have not been tested for statistical significance. Data retrieved 26 December 2026.')]]

doc=Document()

sec=doc.sections[0]

sec.page_width,sec.page_height=Pt(612),Pt(792)

sec.left_margin=sec.right_margin=Pt(44)

sec.top_margin=sec.bottom_margin=Pt(36)

pdf=Canvas('report/analytical_briefing.pdf',pagesize=(612,792))

pdf.setTitle('Windsor’s labour market in provincial context | 2019–2025 and 2026 update')

navy='133047'

teal='006761'

grey='40566A'

styles={'title':(23,25,navy,True,11),'lead':(12,15,navy,False,11),'body':(11.2,15,navy,False,9),'head':(12.5,16,teal,True,5),'note':(10.3,13.5,teal,True,10),'small':(9,11.4,grey,False,5),'label':(9,12,teal,True,14),'foot':(9,12,grey,False,0)}

for i,page in enumerate(pages,1):

    y=750

    for kind,t in [('label','INDEPENDENT RESEARCH     /     WINDSOR CMA  +  ONTARIO                              26 DECEMBER 2026')]+page+[('foot',f'Michael (Minhui) Zou     /     github.com/michaelmhzou                                                         {i}   /   2')]:

        p=doc.add_paragraph()

        fmt=p.paragraph_format

        fmt.space_before=Pt(0)

        if kind=='plot':

            f='report/snapshot/figures/'+t+'.png'

            pdf.drawImage(f,44,y-196.5,524,196.5)

            p.add_run().add_picture(f,width=Pt(524))

            fmt.space_after=Pt(6)

            y-=206

            continue

        size,leading,col,bold,gap=styles[kind]

        if kind=='foot':

            print(i,'remaining',y-52)

            pdf.setStrokeColor(HexColor('#B3C9CF'))

            pdf.line(44,45,568,45)

            y=40

        font='Helvetica-Bold' if bold else 'Helvetica'

        pdf.setFont(font,size)

        pdf.setFillColor(HexColor('#'+col))

        for line in ([t] if kind in ('foot','label') else simpleSplit(t,font,size,524)):

            y-=leading

            if kind in ('foot','label'):

                left,right=line.rsplit(' '*10,1)

                pdf.drawString(44,y,left.rstrip())

                pdf.drawRightString(568,y,right.strip())

            else:

                pdf.drawString(44,y,line)

        y-=gap

        fmt.space_after=Pt(gap)

        fmt.line_spacing=Pt(leading*.94)

        run=p.add_run(" ".join(t.split()) if kind not in ("label","foot") else t)

        run.bold=bold

        run.font.name='Calibri'

        run.font.size=Pt(size)

        run.font.color.rgb=RGBColor.from_string(col)

        if kind=='label' and i==2: fmt.page_break_before=True

    pdf.showPage()

pdf.save()

doc.save('report/analytical_briefing.docx')


