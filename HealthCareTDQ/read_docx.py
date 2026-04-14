import zipfile
import re

def extract_text_from_docx(docx_path):
    with zipfile.ZipFile(docx_path) as zf:
        xml_content = zf.read('word/document.xml').decode('utf-8')
    texts = re.findall(r'<w:t(?: xml:space=\"preserve\")?>(.*?)</w:t>', xml_content)
    return ''.join(texts)

text = extract_text_from_docx(r'e:\OneDrive\0. Uni\4.2\TKPM\HealthCare\tieuluan_01.01_hoangnbv.docx')
with open('output.txt', 'w', encoding='utf-8') as f:
    f.write(text)
