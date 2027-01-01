"""Retry of doc. 666 with key v7 of pandolfini1514 (Kormos, 21 Dec 2026), 31 Dec 2026.
Aligns each line of transcription_666.txt with the letters of reading_666.md (the alignment of
../pandolfini1514/kormos_2026-12-20/spell.py) and counts the reading words whose signs all fit:
under key.tsv (v6 + Phi), under v7 values.tsv, and under both together. Prints the words gained and lost.
Standard library only; run from anywhere: python scripts/retry_v7.py"""
import re,csv,sys,unicodedata
from pathlib import Path
H=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(H.parent/'pandolfini1514'/'kormos_2026-12-20'))
import os; os.chdir(H)
import spell
ORIG=spell.options
def norm(t):
    t=''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(c))
    return re.sub(r'[^a-z]','',t).replace('j','i').replace('v','u')
# v6 values from key.tsv
V6={'vowel':{},'base':{},'token':{},'code':{},'null':set()}
for r in csv.reader(open('key.tsv'),delimiter='\t'):
    if not r or r[0].startswith('#'): continue
    kind,s,v=r[0],r[1],r[2] if len(r)>2 else ''
    if kind=='vowel': V6['vowel'][s]=v
    elif kind=='base': V6['base'][s]=v
    elif kind=='token': V6['token'][s]=v
    elif kind=='code': V6['code'][s]=v
    elif kind=='null': V6['null'].add(s)
    elif kind=='alias': V6['token'].setdefault(s,None); V6.setdefault('alias',{})[s]=v
def opt6(tok):
    tok=tok.rstrip('?')
    tok=V6.get('alias',{}).get(tok,tok) if tok in V6.get('alias',{}) else tok
    if tok in V6['null'] or tok in ('END','{INS}'): return ('',)
    if tok in V6['token'] and V6['token'][tok] is not None: return (norm(V6['token'][tok]),)
    m=re.fullmatch(r'\.(\w+)\.',tok)
    if m: return (norm(V6['code'].get(m[1],m[1])),)
    b,_,s=tok.partition('^')
    if b.endswith('#'): return (norm(V6['base'].get(b[:-1],'?'))*2,)
    if b not in V6['base']: return ('□',)
    out=V6['base'][b]
    for d in s:
        if d in V6['vowel']: out+=V6['vowel'][d]
        elif d in 'nm': out+=d
    return (norm(out),)
# v7: spell.options plus 666 extras
def opt7(tok):
    t=tok.rstrip('?')
    if t in ('END','{INS}','V^0','Θ'): return ('',)
    t={'H':'4#','δ':'G','δ#':'G#'}.get(t,t)
    if t=='Φ': return ('x',)
    o=ORIG(t)
    if o==(spell.OPEN,):
        o2=opt6(tok)
        return o2
    return tuple(x.replace('v','u') for x in o)
def reading_line(s):
    s=re.sub(r'\{\+([^}]*)\}',r'\1',s)
    s=re.sub(r'\{[^{}/]*/\[\.\.\.\]\}','□',s)
    s=re.sub(r'\{[^{}/]*/\[\?([^\]]*)\]\}',r'\1',s)
    s=re.sub(r'\{[^{}/]*/([^{}]*)\}',r'\1',s)
    s=re.sub(r'\[\.\.\.\]','□',s)
    s=re.sub(r'\[(\d+)\]',r'\1',s)
    return s
T={};R={}
for l in open('transcription_666.txt'):
    m=re.match(r'^(\w+): (.*)',l)
    if m: T[m[1]]=m[2].split()
for l in open('reading_666.md'):
    m=re.match(r'^(\w+): (.*)',l)
    if m: R[m[1]]=reading_line(m[2])
def score(opt):
    tot_w=ok_w=0
    for lab,toks in T.items():
        if lab not in R: continue
        words=[w for w in R[lab].split()]
        text='';bounds=[]
        for w in words:
            nw=norm(w) if '□' not in w else '□'
            if not nw: continue
            bounds.append((len(text),len(text)+len(nw),w)); text+=nw
        spell.options=lambda tok,flags=(): opt(tok)
        fit,extra=spell.align([(lab,i,t) for i,t in enumerate(toks)],text,())
        bad=set()
        for k,(val,pj) in fit.items():
            if val is False: 
                # sign not fitting at position pj
                bad.add(pj)
        for (k,pj,txt) in extra:
            for x in range(pj,pj+len(txt)): bad.add(x)
        for a,b,w in bounds:
            if w=='□' or '□' in w: tot_w+=1; continue
            tot_w+=1
            if not any(a<=x<b for x in bad): ok_w+=1
    return ok_w,tot_w
print('v6',score(opt6)); print('v7',score(opt7))
def optU(tok):
    a=set(opt6(tok)); b=set(opt7(tok)); u=tuple(sorted(a|b))
    return u
print('union',score(optU))
# which words change: list words fit under union but not v6
def words_fit(opt):
    res={}
    for lab,toks in T.items():
        if lab not in R: continue
        words=R[lab].split(); text='';bounds=[]
        for w in words:
            nw=norm(w) if '□' not in w else '□'
            if not nw: continue
            bounds.append((len(text),len(text)+len(nw),w)); text+=nw
        spell.options=lambda tok,flags=(): opt(tok)
        fit,extra=spell.align([(lab,i,t) for i,t in enumerate(toks)],text,())
        bad=set(pj for k,(val,pj) in fit.items() if val is False)
        for (k,pj,txt) in extra: bad|=set(range(pj,pj+len(txt)))
        for n,(a,b,w) in enumerate(bounds): res[(lab,n,w)]= ('□' not in w) and not any(a<=x<b for x in bad)
    return res
a=words_fit(opt6); b=words_fit(opt7); u=words_fit(optU)
print('gained by v7 values (union vs v6):',[k[0]+':'+k[2] for k in u if u[k] and not a[k]])
print('lost under v7 alone:',[k[0]+':'+k[2] for k in a if a[k] and not b[k]])
