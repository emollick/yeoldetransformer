# builds the standalone site (for Netlify) from the page source: python3 mksite.py https://the-answering-machine.netlify.app
import os,sys,re,shutil,json
W='/home/user/w/am/web/';S='/home/user/w/site/';URL=(sys.argv[1] if len(sys.argv)>1 else 'https://the-answering-machine.netlify.app').rstrip('/')
for d in('js','kin','data'):
    shutil.rmtree(S+d,ignore_errors=True);shutil.copytree(W+d,S+d)
shutil.copy(W+'fonts.css',S+'fonts.css');shutil.copy(W+'OFL.txt',S+'OFL.txt')
s=open(W+'index.html').read()
s=re.sub(r'<title>.*?</title>\s*','',s,1,re.S);s=re.sub(r'<meta name="claude:[^>]*>\s*','',s);s=re.sub(r'<link rel="stylesheet" href="fonts.css">\s*','',s,1)
m=re.match(r'\s*<style>(.*?)</style>(.*)$',s,re.S);css,body=m.group(1),m.group(2)
assert '<div id="app">' in body
body=body.replace('https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js','./vendor/three.module.min.js');assert 'vendor/three' in body
D='A small language model made of rods, cords, cams and falling tablets. Ask it whether the tea is hot and watch it work out the answer, one word per turn of the drum. Every part moves because the part before it moved.'
head=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>The Answering Machine</title>
<meta name="description" content="{D}">
<meta name="theme-color" content="#0e4435">
<meta property="og:type" content="website">
<meta property="og:title" content="The Answering Machine">
<meta property="og:description" content="{D}">
<meta property="og:url" content="{URL}/">
<meta property="og:image" content="{URL}/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A room-sized machine of green iron, brass and blue cords in a gallery, behind a red rope">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{URL}/">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="stylesheet" href="fonts.css">
<link rel="modulepreload" href="vendor/three.module.min.js">
<style>:root{{color-scheme:light dark;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}body{{margin:0;font:14px system-ui,sans-serif}}img{{max-width:100%}}[hidden]{{display:none!important}}</style>
<style>{css}</style>
</head>
<body>
'''
open(S+'index.html','w').write(head+body.strip()+'\n<noscript>This machine runs in the browser and needs JavaScript.</noscript>\n</body>\n</html>\n')
open(S+'favicon.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0e4435"/><g fill="none" stroke="#e9c987" stroke-width="2"><circle cx="16" cy="16" r="10"/><circle cx="16" cy="16" r="2.6"/><path d="M16 6v7.4M16 18.600V26M6 16h7.400M18.600 16H26M8.900 8.900l5.200 5.200M17.900 17.900l5.200 5.200M8.900 23.100l5.200-5.200M17.900 14.100l5.200-5.200"/></g></svg>')
open(S+'_headers','w').write('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n/vendor/*\n  Cache-Control: public, max-age=31536000, immutable\n')
n=sum(os.path.getsize(os.path.join(a,f)) for a,_,c in os.walk(S) for f in c);print('files',sum(len(c) for _,_,c in os.walk(S)),'bytes',n)
