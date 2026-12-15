"""Equipment Licenses tests. Run: python3 tests/smoke.py   (prints no answers)"""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: bad.append(m)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
BANK = """()=>{ const p=[]; LICENSES.forEach(l=>{ const c=l.bank.filter(q=>q.crit).length; if(c>qCount(l)) p.push(l.tag+': more critical questions than the test has room for');
  if(!l.practical.length) p.push(l.tag+': no hands-on list'); const seen=new Set();
  l.bank.forEach((q,i)=>{ const at=l.tag+' #'+(i+1); if(!q.q||!q.why) p.push(at+': missing text'); if(q.opts.length<2) p.push(at+': too few choices'); if(new Set(q.opts.map(o=>o.trim().toLowerCase())).size!==q.opts.length) p.push(at+': two choices are the same'); if(seen.has(q.q)) p.push(at+': question repeated'); seen.add(q.q); if(q.opts.some(o=>!o.trim())) p.push(at+': blank choice'); });
  for(let k=0;k<300;k++){ const t=buildTest(l); if(t.length!==Math.max(c,qCount(l))) p.push(l.tag+': wrong test length'); if(t.filter(q=>q.crit).length!==c) p.push(l.tag+': a critical question was left off'); if(t.some(q=>q.opts.filter(o=>o.ok).length!==1)) p.push(l.tag+': not exactly one right answer'); if(new Set(t.map(q=>q.q)).size!==t.length) p.push(l.tag+': repeated question on one test'); if(p.length) break; } });
  return {p, n:LICENSES.length, q:LICENSES.reduce((s,l)=>s+l.bank.length,0)}; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chromium"); errs = []
    def page(w=820, h=1180, broken=False):
        p = b.new_context(viewport={"width": w, "height": h}).new_page(); p.on("pageerror", lambda e: errs.append(str(e)))
        if broken: p.add_init_script("Storage.prototype.setItem=function(){ throw new Error('blocked'); }")
        p.goto(U); return p
    def start(p, name="Test Student", lic=0, block=True):
        p.fill("#studentName", name)
        if block: p.select_option("#studentBlock", index=1)
        p.evaluate("(i)=>go({view:'study',id:LICENSES[i].id})", lic); p.check("#readAll"); p.click("#startTest")
    def answer(p, wrong=lambda q: False):   # wrong(q) -> miss this question
        for i, q in enumerate(p.evaluate("()=>current.test.map(q=>({crit:q.crit,ok:q.opts.findIndex(o=>o.ok),n:q.opts.length}))")): p.check("#q%do%d" % (i, (q["ok"] + 1) % q["n"] if wrong(q) else q["ok"]))
    p = page(); r = p.evaluate(BANK); check(not r["p"], f"question banks are sound ({r['n']} licenses, {r['q']} questions) " + "; ".join(r["p"][:6]))
    for i in range(r["n"]):
        start(p, lic=i); answer(p); p.click("#testForm button[type=submit]")
        if not p.query_selector(".cert"): check(False, "a perfect test earns license %d" % i)
    check(p.evaluate("()=>Object.keys(myPasses()).length") == r["n"], "a perfect test earns every license")
    code = p.inner_text(".code"); lid = p.evaluate("()=>current.id"); p.click("#tabDirector"); p.fill("#vName", "test   STUDENT"); p.select_option("#vLic", lid); p.fill("#vCode", code.lower()); p.click("#verifyBtn"); check("Valid" in p.inner_text("#verdict"), "the Director page accepts a real code")
    p.fill("#vName", "Someone Else"); p.click("#verifyBtn"); check("No match" in p.inner_text("#verdict"), "and refuses it for another student")
    p = page(); start(p); n = [0]
    def one(q):
        if q["crit"] and not n[0]: n[0] = 1; return True
        return False
    answer(p, one); p.click("#testForm button[type=submit]"); check(p.query_selector(".result.fail") is not None, "missing one critical question fails the test")
    p = page(); start(p); p.click("#testForm button[type=submit]"); check(p.is_visible("#incomplete"), "a blank test can't be submitted")
    p = page(); p.evaluate("()=>go({view:'study',id:LICENSES[0].id})"); p.check("#readAll"); p.click("#startTest"); check(p.is_visible("#nameWarn"), "no test without a name and block")
    for name in ("José Núñez", "Zoë O'Neil-Smith", "李 明", "Анна Петрова"):
        p = page(); start(p, name); answer(p); p.click("#testForm button[type=submit]"); check(p.query_selector(".cert") is not None and name in p.inner_text(".cert"), f"{name} gets a certificate")
    p = page(); start(p, "José Núñez"); answer(p); p.click("#testForm button[type=submit]"); c = p.inner_text(".code"); p.click("#tabDirector"); p.fill("#vName", "Jose Nunez"); p.fill("#vCode", c); p.click("#verifyBtn"); check("Valid" in p.inner_text("#verdict"), "a code checks out when the name is typed without accents")
    old = p.evaluate("()=>{ const s='jos'+'nez'+'|basics|2026-11-02|'+SALT; return b32(fnv(s,2166136261))+'-'+b32(fnv(s,0x9747b28c)); }"); p.fill("#vName", "José Nez"); p.fill("#vDate", "2026-11-02"); p.select_option("#vLic", "basics"); p.fill("#vCode", old); p.click("#verifyBtn"); check("Valid" in p.inner_text("#verdict"), "codes issued before today still check out")
    p = page(); start(p); answer(p); p.fill("#studentName", ""); p.click("#testForm button[type=submit]"); check(p.query_selector(".cert") is not None and "Test Student" in p.inner_text(".cert"), "clearing the name box mid-test doesn't lose the license")
    p = page(broken=True); start(p); answer(p); p.click("#testForm button[type=submit]"); check(p.query_selector(".cert") is not None, "the certificate shows even when the browser can't save")
    for w, h in ((820, 1180), (1366, 768), (390, 844)):
        p = page(w, h); over = []
        for v in ("{view:'home'}", "{view:'study',id:LICENSES[2].id}", "{view:'director'}"):
            p.evaluate("()=>go(%s)" % v); over.append(p.evaluate("()=>document.documentElement.scrollWidth-innerWidth"))
        check(max(over) <= 1, f"no sideways scrolling at {w}x{h}")
    check(not errs, "no page errors " + str(errs[:3])); b.close()
print("\n%d failure(s)" % len(bad)); sys.exit(1 if bad else 0)
