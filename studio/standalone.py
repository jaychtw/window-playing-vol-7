"""Build an offline HTML file with embedded CSS, scripts and compressed model."""
import base64
from pathlib import Path

root = Path(__file__).resolve().parents[1]
def b64(file):
    return base64.b64encode((root/file).read_bytes()).decode('ascii')

html = (root/'index.html').read_text()
html = html.replace('<link rel="stylesheet" href="studio.css">', '<style>'+ (root/'studio.css').read_text()+'</style>')
html = html.replace('assets/helmet.svg', 'data:image/svg+xml;base64,'+b64('assets/helmet.svg'))
for name in ['assets/three.min.js','model.js','motion.js','app.js']:
    source = (root/name).read_text()
    if name=='model.js':
        needle = "await fetch('assets/mark44.bin')"
        assert needle in source
        source = source.replace(needle, "new Response(Uint8Array.from(atob('"+b64('assets/mark44.bin')+"'),c=>c.charCodeAt(0)))")
    source=source.replace('</script',r'<\/script')
    html=html.replace('<script src="'+name+'"></script>','<script>\n'+source+'\n</script>')
assert '<script src=' not in html
(root/'Window-Playing-VII.html').write_text(html)
