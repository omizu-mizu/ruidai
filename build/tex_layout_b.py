# 案Bのレイアウト（補足枠・小問間の余白・ディスプレイ体）を tex に一度だけかける変換。src/*.tex には適用済み。
import re,sys
src,dst=sys.argv[1],sys.argv[2]
s=open(src).read()
if '\\newtcolorbox{hosoku}' in s: sys.exit('already applied')
# 定義の追加
s=s.replace("  before skip=3pt,after skip=8pt}\n","  before skip=3pt,after skip=8pt,before upper={\\everymath{\\displaystyle}\\lineskiplimit=5pt\\lineskip=5pt}}\n% 補足（小さい字の枠）\n\\newtcolorbox{hosoku}{enhanced,breakable,colback=red!2,colframe=white,boxrule=0pt,\n  borderline west={0.6pt}{0pt}{red!45!black},borderline east={0.6pt}{0pt}{red!45!black},arc=0pt,\n  left=6pt,right=6pt,top=1pt,bottom=1pt,left skip=1.5em,fontupper=\\small\\color{red!45!black},before skip=3pt,after skip=5pt}\n",1)
s=s.replace("fontupper=\\small,before skip=2pt,after skip=3pt,\n  title={STEP}","fontupper=\\small\\everymath{},before skip=2pt,after skip=3pt,\n  title={STEP}",1)
s=s.replace("nobeforeafter,tcbox width=auto limited]{\\small{","nobeforeafter,tcbox width=auto limited]{\\everymath{}\\small{",1)
L=s.split('\n');out=[];i=0;inkai=False;depth=0
BR=re.compile(r'\\\\(\[[^\]]*\])?\s*$')
def content(l): return re.sub(r'^\\hspace\*\{[^}]*\}','',l).strip()
def is_point_line(c): 
    if not c.startswith('\\point{'): return False
    d=0
    for k,ch in enumerate(c):
        d+={'{':1,'}':-1}.get(ch,0)
        if d==0 and k>6: return BR.sub('',c[k+1:]).strip()==''
    return False
while i<len(L):
    l=L[i]
    if l.startswith('\\begin{kai}'): inkai=True
    if l.startswith('\\end{kai}'): inkai=False
    if inkai:
        if re.search(r'\\begin\{(tikzpicture|steps)\}',l): depth+=1
        if depth==0:
            c=content(l)
            if c.startswith('（') or is_point_line(c):
                grp=[];pd=0
                while i<len(L):
                    c=content(L[i])
                    if pd==0 and not (c.startswith('（') or is_point_line(c)): break
                    grp.append(BR.sub('',c)); pd=max(0,pd+c.count('（')-c.count('）')); i+=1
                if out and BR.search(out[-1]): out[-1]=BR.sub('',out[-1])
                out.append('\\begin{hosoku}'); out.append('\\\\\n'.join(grp)); out.append('\\end{hosoku}')
                continue
            if re.match(r'\((\d+)\)\\ ',l) and not l.startswith('(1)'):
                if out and BR.search(out[-1]): out[-1]=BR.sub(r'\\\\[10pt]',out[-1])
                else: out.append('\\vspace{8pt}')
        if re.search(r'\\end\{(tikzpicture|steps)\}',l): depth-=1
    out.append(l); i+=1
open(dst,'w').write('\n'.join(out))
