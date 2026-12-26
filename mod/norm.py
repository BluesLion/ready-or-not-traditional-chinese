import re
C='\u4e00-\u9fff';TG=r'(?:<[^>]*>)*'
def norm(s):
    """中英重複、標點混用、多餘空格"""
    if not re.search(f'[{C}]',s): return s
    s=s.replace('霓虹Neon','霓虹').replace('光著腚','光著屁股').replace('嘭','砰').replace('<Red>PAGE UP</>','<Red>向上翻頁鍵</>')
    s=re.sub(r'\s*\[ADD NARRATIVE PARAGRAPH\]\s*$','',s)
    s=re.sub(r'\.{2,}…+','……',s)
    for a,b in('!！','?？'): s=re.sub(f'([{C}]{TG})\\{a}',lambda m:m[1]+b,s)
    s=re.sub(f'([{C}]):(?=\\s|$)',r'\1：',s)
    s=s.replace('<BOLD>(.357 馬格南)</>','<BOLD>（.357 馬格南）</>')
    s=re.sub(f'([{C}，。》]{TG}) +(?={TG}[{C}《])',lambda m:m[1] if '<' in m[0] or '<' in s[m.end():m.end()+1] else m[0],s)
    return s
