"""Optional Playwright/Chromium local release QA. No affiliate visits or downloads."""
import json, sys, re
from pathlib import Path
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8765'
root=Path(__file__).resolve().parents[1]
paths=[x.text.removeprefix('https://gafraz.com') for x in ET.parse(root/'sitemap.xml').findall('.//{*}loc')]
report={'base':base,'pages':[],'interactions':{},'errors':[]}
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 for w in (320,390,1440):
  ctx=browser.new_context(viewport={'width':w,'height':900})
  page=ctx.new_page();errors=[];requests=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('console',lambda m: errors.append(m.text) if m.type=='error' else None)
  page.on('request',lambda r:requests.append(r.url))
  for path in paths:
   errors.clear();requests.clear()
   response=page.goto(base+path,wait_until='load',timeout=25000)
   page.evaluate("Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode().catch(()=>null)}))")
   result=page.evaluate("""() => ({title:document.title,h1:document.querySelector('h1').textContent.trim(),width:document.documentElement.scrollWidth,viewport:innerWidth,images:[...document.images].map(i=>({src:i.getAttribute('src'),loaded:i.complete&&i.naturalWidth>0})),links:document.querySelectorAll('a').length,main:!!document.querySelector('main'),canonical:document.querySelector('link[rel=canonical]')?.href})""")
   # First focusable element should be skip link; check actual keyboard focus.
   page.keyboard.press('Tab')
   result['keyboard_first_focus']=page.evaluate("document.activeElement.tagName+' '+document.activeElement.textContent.trim()")
   result.update({'path':path,'status':response.status,'console_errors':list(errors),'remote_requests':[u for u in requests if not u.startswith(base+'/') and not u.startswith('data:')]})
   report['pages'].append(result)
   if result['width']>w or result['status']!=200 or errors or any(not i['loaded'] for i in result['images']) or result['remote_requests'] or 'Skip to content' not in result['keyboard_first_focus']:
    report['errors'].append({'width':w,'path':path,'details':result})
  if w in (390,1440):
   page.goto(base+'/directory/');q=page.locator('#query'); q.fill('backup'); backup=page.locator('#directory-count').inner_text()
   q.fill('zzzzunknown');empty=page.locator('#no-match').is_visible();q.fill('');page.locator('#category').select_option('Networking');cat=page.locator('#directory-count').inner_text()
   page.goto(base+'/tools/');cost=page.locator('#cost-result').inner_text();poe=page.locator('#poe-result').inner_text()
   page.locator('#a-renew').fill('0');change=page.locator('#cost-result').inner_text()
   page.locator('#horizon').fill('0');invalid=page.locator('#cost-result').inner_text();page.locator('#horizon').fill('36')
   page.locator('#checklist input').first.check();checked=page.locator('#check-result').inner_text();page.locator('#reset-check').click();reset=page.locator('#check-result').inner_text()
   page.locator('#powered').fill('0');invalid_poe=page.locator('#poe-result').inner_text()
   z={'directory_backup':backup,'directory_no_match':empty,'directory_category':cat,'cost_default':cost,'cost_changed':change,'invalid_cost':invalid,'poe':poe,'invalid_poe':invalid_poe,'check':checked,'reset':reset}
   report['interactions'][str(w)]=z
   if not (backup.startswith('3 of') or backup.startswith('4 of') or backup.startswith('5 of')) or not empty or not cat.startswith('1 of') or '$276.00' not in cost or '$216.00' not in cost or '$60.00' not in cost or '$60.00' not in change or 'valid nonnegative' not in invalid or '22 physical ports' not in poe or '110 W' not in poe or 'consistent' not in invalid_poe or not checked.startswith('1 of 8') or not reset.startswith('0 of 8'):
     report['errors'].append({'interaction_width':w,'results':z})
  ctx.close()
 browser.close()
print(json.dumps(report,indent=2))
raise SystemExit(bool(report['errors']))
