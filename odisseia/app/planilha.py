# -*- coding: utf-8 -*-
"""0.84.0 (a ideia OD-R05): uma planilha do Excel (.xlsx) de uma aba, só com a biblioteca padrão, como a do EconomIA: o cabeçalho em
negrito, parado no alto, e as datas como datas (o Excel ordena e filtra por elas)."""
import io
import re
import zipfile
from datetime import date
from xml.sax.saxutils import escape

TIPO = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
DIA_ZERO = date(1899, 12, 30)  # o dia 0 do Excel
FORA = re.compile("[\\x00-\\x08\\x0b\\x0c\\x0e-\\x1f\\ufffe\\uffff]")  # o que o XML não aceita
CAB = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
DOC = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PAC = "http://schemas.openxmlformats.org/package/2006"
FOLHA = "application/vnd.openxmlformats-officedocument.spreadsheetml."


def _celula(ref, v, cabecalho):
    if v is None or v == "":
        return ""
    if isinstance(v, date):
        return f'<c r="{ref}" s="2"><v>{(v - DIA_ZERO).days}</v></c>'
    return f'<c r="{ref}" t="inlineStr"{' s="1"' if cabecalho else ""}><is><t xml:space="preserve">{escape(FORA.sub("", str(v)))}</t></is></c>'


def xlsx(aba, cabecalho, linhas, larguras):
    """Os bytes da planilha: aba: o nome dela; cabecalho: os nomes das colunas (até 26); linhas: listas de textos, datas ou None."""
    corpo = "".join(f'<row r="{n}">{"".join(_celula(f"{chr(65 + c)}{n}", v, n == 1) for c, v in enumerate(linha))}</row>' for n, linha in enumerate([cabecalho, *linhas], 1))
    cols = "".join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(larguras, 1))
    partes = {
        "[Content_Types].xml": f'{CAB}<Types xmlns="{PAC}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                               f'<Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{FOLHA}sheet.main+xml"/>'
                               f'<Override PartName="/xl/worksheets/sheet1.xml" ContentType="{FOLHA}worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="{FOLHA}styles+xml"/></Types>',
        "_rels/.rels": f'{CAB}<Relationships xmlns="{PAC}/relationships"><Relationship Id="rId1" Type="{DOC}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": f'{CAB}<workbook {NS} xmlns:r="{DOC}"><sheets><sheet name="{escape(aba)}" sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": f'{CAB}<Relationships xmlns="{PAC}/relationships"><Relationship Id="rId1" Type="{DOC}/worksheet" Target="worksheets/sheet1.xml"/>'
                                      f'<Relationship Id="rId2" Type="{DOC}/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml": f'{CAB}<styleSheet {NS}><numFmts count="1"><numFmt numFmtId="164" formatCode="dd/mm/yyyy"/></numFmts>'
                         '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
                         '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
                         '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                         '<cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
                         '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs></styleSheet>',
        "xl/worksheets/sheet1.xml": f'{CAB}<worksheet {NS}><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>'
                                    f'<cols>{cols}</cols><sheetData>{corpo}</sheetData></worksheet>',
    }
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, txt in partes.items():
            z.writestr(nome, txt)
    return buf.getvalue()
