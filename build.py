#!/usr/bin/env python3
"""Convert French Wiktionary Wiktextract JSONL into Kindle dictionary source."""
import argparse, gzip, json, re, unicodedata
from pathlib import Path
from collections import defaultdict
from html import escape
from urllib.parse import quote
from xml.etree import ElementTree as ET
NS='https://kindlegen.s3.amazonaws.com/AmazonKindlePublishingGuidelines.pdf'

def norm(s): return unicodedata.normalize('NFC',s.strip())

def rows(path, lang):
    opener=gzip.open if str(path).endswith('.gz') else open
    with opener(path,'rt',encoding='utf-8') as f:
        for line in f:
            x=json.loads(line)
            if x.get('lang_code')!=lang: continue
            w=norm(x.get('word',''))
            if not w: continue
            et=x.get('etymology_text','')
            senses=[g for s in x.get('senses',[]) for g in s.get('glosses',[]) if isinstance(g,str)]
            forms={norm(y['form']) for y in x.get('forms',[]) if isinstance(y.get('form'),str) and not set(y.get('tags',[])) & {'romanization','table-tags','class','canonical'} and len(y['form'])<100 and re.search(r'\w',y['form'])}
            forms.discard(w)
            if senses or et:
                yield w, {'pos':x.get('pos',''), 'etymology':et,'glosses':senses,'forms':sorted(forms), 'source': 'https://fr.wiktionary.org/wiki/'+quote(w,safe='')}

def emit(entries,out,lang):
    out.mkdir(parents=True,exist_ok=True)
    files=[]; words=sorted(entries,key=lambda x:(x.casefold(),x))
    if not words: raise ValueError('No entries found')
    for start in range(0,len(words),2000):
        filename=f'entries-{start//2000:04d}.xhtml'; files.append(filename)
        parts=[f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:idx="{NS}" xmlns:mbp="{NS}"><head><title>Étymologies</title><meta http-equiv="Content-Type" content="text/html; charset=utf-8" /></head><body><mbp:frameset>']
        for i,w in enumerate(words[start:start+2000],start+1):
            items=entries[w]; forms=sorted({v for x in items for v in x['forms']} - {w})
            infl='<idx:infl>'+''.join(f'<idx:iform value="{escape(v,quote=True)}" />' for v in forms)+'</idx:infl>' if forms else ''
            parts.append(f'<idx:entry name="headword" scriptable="yes" spell="yes" id="w{i}"><idx:short><idx:orth value="{escape(w,quote=True)}"><b>{escape(w)}</b>{infl}</idx:orth>')
            seen=set()
            for x in items:
                key=(x['pos'],x['etymology'],tuple(x['glosses']))
                if key in seen: continue
                seen.add(key)
                parts.append('<p><b>'+escape(x['pos'])+'</b></p>')
                if x['etymology']: parts.append('<p><b>Étymologie :</b> '+escape(x['etymology'])+'</p>')
                else: parts.append('<p>Étymologie non renseignée par la source.</p>')
                for g in x['glosses']: parts.append('<p>'+escape(g)+'</p>')
                if not DEMO: parts.append('<p>Source : <a href="'+escape(x['source'],quote=True)+'">'+escape(x['source'])+'</a></p>')
            parts.append('</idx:short></idx:entry><hr/>')
        parts.append('</mbp:frameset></body></html>')
        (out/filename).write_text('\n'.join(parts),encoding='utf-8'); ET.parse(out/filename)
    credits = 'Original demonstration entries (CC0).' if DEMO else 'Données : contributeurs du Wiktionnaire francophone, extraites par Wiktextract / Kaikki.org. CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/ ; liens vers les pages et leurs historiques dans les entrées. Adaptations : sélection et mise en forme. https://kaikki.org/frwiktionary/rawdata.html'
    (out/'credits.xhtml').write_text('<html xmlns="http://www.w3.org/1999/xhtml"><head><title>Sources et licences</title></head><body><h1>Sources et licences</h1><p>'+escape(credits)+'</p></body></html>',encoding='utf-8')
    manifest='<item id="credits" href="credits.xhtml" media-type="application/xhtml+xml"/>'+''.join(f'<item id="c{i}" href="{p}" media-type="application/xhtml+xml"/>' for i,p in enumerate(files))
    spine='<itemref idref="credits"/>'+''.join(f'<itemref idref="c{i}"/>' for i in range(len(files)))
    title=f'Étymologies {lang}–fr'+(' (démo)' if DEMO else '')
    opf=f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="2.0" unique-identifier="bookid"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{escape(title)}</dc:title><dc:identifier id="bookid">urn:etymology-kindle:{escape(lang)}:fr{':demo' if DEMO else ''}</dc:identifier><dc:language>{escape(lang)}</dc:language><dc:creator>Etymology Kindle contributors</dc:creator><x-metadata><DictionaryInLanguage>{escape(lang)}</DictionaryInLanguage><DictionaryOutLanguage>fr</DictionaryOutLanguage><DefaultLookupIndex>headword</DefaultLookupIndex></x-metadata></metadata><manifest>{manifest}</manifest><spine>{spine}</spine></package>'''
    (out/'dictionary.opf').write_text(opf,encoding='utf-8'); ET.parse(out/'dictionary.opf')
    print(f'{len(words)} headwords, {len(files)} content files')

DEMO=False
def main():
    global DEMO
    p=argparse.ArgumentParser(); p.add_argument('input',type=Path); p.add_argument('--lang',default='es'); p.add_argument('--out',type=Path,default=Path('build')); p.add_argument('--words',nargs='*'); a=p.parse_args()
    DEMO=a.input.name=='demo.jsonl'
    data=defaultdict(list); wanted=set(a.words or [])
    for w,x in rows(a.input,a.lang):
        if not wanted or w in wanted: data[w].append(x)
    emit(data,a.out,a.lang)
if __name__=='__main__': main()
