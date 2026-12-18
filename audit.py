"""Rebuild the aggregate report from UCI Online Retail."""
from pathlib import Path
from zipfile import ZipFile
from urllib.request import urlretrieve
import pandas as pd
from openpyxl.styles import Font,PatternFill
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import DataBarRule
root=Path(__file__).parent
source=root/'source.zip'
if not source.exists(): urlretrieve('https://archive.ics.uci.edu/static/public/352/online+retail.zip',source)
with ZipFile(source) as z, z.open('Online Retail.xlsx') as f:
    d=pd.read_excel(f,usecols=['InvoiceNo','Quantity','InvoiceDate','UnitPrice','Country'])
d['Month']=d.InvoiceDate.dt.strftime('%Y-%m')
cancel=d.InvoiceNo.astype(str).str.upper().str.startswith('C')
sale=(~cancel)&(d.Quantity>0)&(d.UnitPrice>0)
credit=cancel&(d.Quantity<0)&(d.UnitPrice>0)
value=d.Quantity*d.UnitPrice
d['Gross GBP']=value.where(sale,0)
d['Cancelled GBP']=(-value).where(credit,0)
d['Review lines']=(~(sale|credit)).astype(int)
d['Lines']=1
def summary(key):
    a=d.groupby(key,dropna=False)[['Lines','Gross GBP','Cancelled GBP','Review lines']].sum()
    a['Net GBP']=a['Gross GBP']-a['Cancelled GBP']
    a['Value share']=a['Cancelled GBP']/a['Gross GBP'].replace(0,float('nan'))
    return a
months=summary('Month')
markets=summary('Country').sort_values('Cancelled GBP',ascending=False)
print(len(d),int(credit.sum()),months.sum().iloc[:5].to_dict(),markets.head(3).to_string(),flush=True)
for frame,name in [(months,'monthly'),(markets,'markets')]:
    frame.to_csv(root/(name+'.csv'),float_format='%.6f')
with pd.ExcelWriter(root/'Audit.xlsx',engine='openpyxl') as writer:
    for frame,name in [(months,'Monthly'),(markets,'Markets')]:
        frame.to_excel(writer,sheet_name=name,startrow=3)
        sheet=writer.sheets[name]
        sheet.sheet_view.showGridLines=False
        sheet.freeze_panes='B5'
        sheet.merge_cells('A1:G1')
        sheet['A1']='Cancellations by '+frame.index.name.lower()+'   /   UCI Online Retail'
        sheet.merge_cells('A2:G2')
        sheet['A2']='Share = cancelled value / gross sales in the same period. December 2011 ends on the 9th.'
        sheet.auto_filter.ref='A4:G'+str(sheet.max_row)
        for col,w in zip('ABCDEFG',[25,14,20,21,17,20,18]):sheet.column_dimensions[col].width=w
        for i in range(5,sheet.max_row+1):
            sheet[f'F{i}']=f'=C{i}-D{i}'
            sheet[f'G{i}']=f'=IF(C{i}=0,"",D{i}/C{i})'
            for col in 'CDF':sheet[f'{col}{i}'].number_format='"£"#,##0.00;("£"#,##0.00);"-"'
            sheet[f'G{i}'].number_format='0.0%'
            for col in 'BCD E'.replace(' ',''):sheet[f'{col}{i}'].font=Font(color='194D87')
        for i in [1,4]:
            sheet.row_dimensions[i].height=28
            for cell in sheet[i]:
                cell.fill=PatternFill('solid',fgColor='163E49')
                cell.font=Font(color='FFFFFF',bold=True,size=14 if i==1 else 11)
        sheet.conditional_formatting.add(f'G5:G{sheet.max_row}',DataBarRule(start_type='min',end_type='max',color='8BDCC2'))
        if name=='Monthly':
            chart=BarChart()
            chart.type='col'
            chart.title='Monthly cancellation value (GBP)'
            chart.add_data(Reference(sheet,min_col=4,min_row=4,max_row=sheet.max_row),titles_from_data=True)
            chart.set_categories(Reference(sheet,min_col=1,min_row=5,max_row=sheet.max_row))
            chart.legend=None
            chart.width=24
            sheet.add_chart(chart,'A20')
    notes=writer.book.create_sheet('Definitions')
    notes.column_dimensions['A'].width=116
    for line in ['Daqing Chen, Online Retail (2015), UCI. CC BY 4.0. https://doi.org/10.24432/C5BW33',
        'Positive price and quantity on a non-C invoice count as gross sales. Negative quantities on C invoices at positive prices count as cancellations.',
        'Review lines are excluded from both totals. Values include service codes and postage. Repeated lines are retained.',
        'Net is gross less cancellations in this extract. Credits can concern earlier periods. This is not a cohort return rate.',
        'Filter Markets to prioritize credit review by absolute GBP, then inspect share and transaction volume.']:
        notes.append([line])
        notes.row_dimensions[notes.max_row].height=30
        notes.cell(notes.max_row,1).alignment=__import__('openpyxl').styles.Alignment(wrap_text=True)
