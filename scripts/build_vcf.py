import base64, io, textwrap
from PIL import Image

SRC = '/home/claude/caballaro-ops/site/kevin-headshot.jpg'
OUT = '/home/claude/caballaro-ops/site/kevin.vcf'

im = Image.open(SRC).convert('RGB').resize((400, 400), Image.LANCZOS)

# shrink until the base64 payload is comfortably small
for q in (82, 75, 68, 60, 52):
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=q, optimize=True, progressive=False)
    raw = buf.getvalue()
    if len(raw) <= 55000:
        break
print('jpeg bytes', len(raw), 'quality', q)

b64 = base64.b64encode(raw).decode('ascii')


def fold(prop):
    """vCard 3.0 line folding: first line <= 75 chars, continuations start with a space."""
    out = [prop[:75]]
    rest = prop[75:]
    while rest:
        out.append(' ' + rest[:74])
        rest = rest[74:]
    return '\r\n'.join(out) + '\r\n'


photo = fold('PHOTO;ENCODING=b;TYPE=JPEG:' + b64)

lines = [
    'BEGIN:VCARD',
    'VERSION:3.0',
    'N:Caballaro;Kevin;;;',
    'FN:Kevin Caballaro',
    'ORG:Caballaro Agency',
    'TITLE:Founder, Caballaro Agency | VP, Exponent',
    'TEL;TYPE=WORK,VOICE:(281) 660-8741',
    'TEL;TYPE=CELL,VOICE:(832) 646-9996',
    'EMAIL;TYPE=INTERNET,WORK:kevin@caballaroagency.com',
    'EMAIL;TYPE=INTERNET,WORK:kcaballaro@exponentx.net',
    'ADR;TYPE=WORK:;Ste 1700;1800 W Loop S;Houston;TX;77027;USA',
    'URL:https://kevincaballaro.com',
]
note = ('NOTE:Insurance and wealth strategy, Houston TX. Licensed Life, Health, '
        'P&C, Securities. Insurance: kevin@caballaroagency.com. Business planning: '
        'kcaballaro@exponentx.net.')

out = '\r\n'.join(lines) + '\r\n' + photo + fold(note) + 'END:VCARD\r\n'
open(OUT, 'w', newline='').write(out)
print('vcf bytes', len(out.encode()))
