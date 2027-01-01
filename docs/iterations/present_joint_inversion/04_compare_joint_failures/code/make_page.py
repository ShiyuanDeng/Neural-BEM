"""Put the data and the fonts into the template. The result is one file that needs no network."""
import argparse
import base64
import hashlib
from pathlib import Path

HERE = Path(__file__).parent
FACES = [('Inter', '400 600', 'inter-latin.woff2'), ('Inter Tight', '700', 'inter-tight-700-latin.woff2')]

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--data', type=Path, required=True)
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
fonts = ''.join(f"@font-face{{font-family:'{name}';font-weight:{weight};font-display:swap;src:url(data:font/woff2;base64,"
                f"{base64.b64encode((HERE/'fonts'/file).read_bytes()).decode()}) format('woff2')}}\n" for name, weight, file in FACES)
page = (HERE/'page.html').read_text()
for mark, text in (('/*FONTS*/', fonts), ('/*DATA*/', args.data.read_text())):
    assert page.count(mark) == 1 and '</script' not in text
    page = page.replace(mark, text)
args.out.write_text(page)
print(args.out, len(page), hashlib.sha256(page.encode()).hexdigest())
