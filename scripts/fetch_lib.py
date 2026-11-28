import re,html,json,os,subprocess,time,sys
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
def table(h,sid):
  try:
    return _table(h,sid)
  except Exception:
    return None
def _table(h,sid):
    if 'id="%s"'%sid not in h: return None
    sec=h[h.index('id="%s"'%sid):];sec=sec[:sec.index('</table>')]
    out=[]
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',sec,re.S):
        out.append([re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',c))).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S)])
    return out
def get(url):
    for k in range(4):
        p=subprocess.run(['curl','-s','-L','-m','40','-A',UA,'-w','\n%{http_code}',url],capture_output=True,text=True).stdout
        body,_,code=p.rpartition('\n')
        if code=='200': return body
        if code=='404': return None
        time.sleep(10*(k+1))
    return None
