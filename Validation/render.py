from pathlib import Path as P
import base64,markdown
txt=P('Review.md').read_text()
body=markdown.markdown(txt,extensions=['tables'])
for k in ['RF.png','SI.png']:
 body=body.replace('src="'+k+'"','src="data:image/png;base64,'+base64.b64encode(P(k).read_bytes()).decode()+'"')
P('Review.html').write_text('''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Keychain • prototype review</title>
<style>
body{background:#f4f7f8;color:#172f47;margin:0;font:16px/1.55 system-ui}main{background:white;padding:3% 6%;max-width:1050px;margin:auto}h1{font-size:clamp(1.7em,4vw,2.7em);letter-spacing:-.035em}h1+p{padding:1em 1.3em;background:#fff0e0;border-left:4px solid #b44412}h2{margin-top:2em;border-top:2px solid #007b86;padding-top:.6em}a{color:#006d79}table{border-collapse:collapse;font-size:.93em;width:100%}td,th{text-align:left;padding:.6em .7em;border-bottom:1px solid #dce6ea}th{color:white;background:#162f45}tr:nth-child(2n){background:#f3f8fa}img{width:100%}li{margin:1em 0}header{font-size:.85em;color:#007b86;font-weight:600;letter-spacing:.12em}@media print{main{padding:0}body{font-size:11px}h2{break-before:page}tr,li,img{break-inside:avoid}}@media(max-width:600px){table{display:block;overflow:auto}main{padding:1rem}td{min-width:8em}}</style><main><header>ENGINEERING REVIEW &nbsp; / &nbsp; REV U + REV V</header>'''+body+'</main></html>')
