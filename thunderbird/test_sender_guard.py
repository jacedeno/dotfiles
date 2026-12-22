# End-to-end test on a throwaway profile: headless Thunderbird + fake SMTP + Marionette.
# Run on a desktop with Thunderbird closed: python3 -I test_sender_guard.py .
import json,os,shutil,socket,subprocess,sys,threading,time
from pathlib import Path
APP=Path.home()/".var/app/net.thunderbird.Thunderbird"; P=APP/"sgtest"; SRC=Path(sys.argv[1])
shutil.rmtree(P,ignore_errors=True); P.mkdir()
SIG=lambda t:json.dumps(f"<b>{t}</b>")
(P/"prefs.js").write_text("\n".join(f'user_pref("{k}", {json.dumps(v)});' for k,v in {
"mail.accountmanager.accounts":"account1,account2","mail.accountmanager.defaultaccount":"account1","mail.accountmanager.localfoldersserver":"server2",
"mail.account.account1.identities":"id1","mail.account.account1.server":"server1","mail.account.account2.server":"server2","mail.account.lastKey":2,
"mail.server.server1.type":"pop3","mail.server.server1.hostname":"127.0.0.1","mail.server.server1.userName":"t","mail.server.server1.name":"t","mail.server.server1.port":1,"mail.server.server1.login_at_startup":False,"mail.server.server1.check_new_mail":False,"mail.server.server1.directory-rel":"[ProfD]Mail/t",
"mail.server.server2.type":"none","mail.server.server2.hostname":"Local Folders","mail.server.server2.userName":"nobody","mail.server.server2.name":"Local Folders","mail.server.server2.directory-rel":"[ProfD]Mail/Local Folders",
"mail.identity.id1.fullName":"Test","mail.identity.id1.useremail":"one@example.com","mail.identity.id1.smtpServer":"smtp1","mail.identity.id1.valid":True,"mail.identity.id1.fcc":False,
"mail.smtpservers":"smtp1","mail.smtp.defaultserver":"smtp1","mail.smtpserver.smtp1.hostname":"127.0.0.1","mail.smtpserver.smtp1.port":2525,"mail.smtpserver.smtp1.try_ssl":0,"mail.smtpserver.smtp1.authMethod":1,
"mail.shell.checkDefaultClient":False,"app.update.enabled":False,"datareporting.policy.dataSubmissionEnabled":False,"mail.spam.manualMark":False,"marionette.port":2829}.items())+"\n")
(P/"s1.html").write_text("<b>SIG-ONE</b>"); (P/"s2.html").write_text("<b>SIG-TWO</b>")
print(subprocess.run([sys.executable,str(SRC/"install.py"),"--profile",str(P),"--add-identity","Test <two@example.org>","--signature",f"one@example.com={P}/s1.html","--signature",f"two@example.org={P}/s2.html"],capture_output=True,text=True))
mails=[]
def smtp():
    s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(("127.0.0.1",2525)); s.listen(5)
    while True:
        c,_=s.accept(); f=c.makefile("rwb"); w=lambda t:(f.write(t.encode()+b"\r\n"),f.flush()); w("220 x"); env=""
        while (l:=f.readline()):
            u=l.decode().strip(); U=u.upper()
            if U.startswith("EHLO"): w("250 x")
            elif U.startswith("MAIL"): env=u; w("250 ok")
            elif U=="DATA":
                w("354 go"); b=b""
                while (d:=f.readline())!=b".\r\n": b+=d
                mails.append((env,b.decode())); w("250 ok")
            elif U=="QUIT": w("221 bye"); break
            else: w("250 ok")
        c.close()
threading.Thread(target=smtp,daemon=True).start()
log=open(P/"log.txt","w")
subprocess.Popen(["flatpak","run","--env=MOZ_REMOTE_ALLOW_SYSTEM_ACCESS=1","net.thunderbird.Thunderbird","--headless","--no-remote","--marionette","--remote-allow-system-access","--profile",str(P)],stdout=log,stderr=log)
class M:
    def __init__(s):
        for _ in range(120):
            try: s.k=socket.create_connection(("127.0.0.1",2829),30); break
            except OSError: time.sleep(.25)
        s.i=0; s.rd()
    def rd(s):
        n=b""
        while (c:=s.k.recv(1))!=b":": n+=c
        b=b""
        while len(b)<int(n): b+=s.k.recv(int(n)-len(b))
        return json.loads(b)
    def cmd(s,n,p={}):
        s.i+=1; m=json.dumps([0,s.i,n,p]); s.k.sendall(f"{len(m)}:{m}".encode()); r=s.rd()
        if r[2]: raise RuntimeError(r[2]["message"])
        return r[3]
    def js(s,code): return s.cmd("WebDriver:ExecuteAsyncScript",{"script":"const done=arguments[arguments.length-1];(async()=>{"+code+"})().then(done,e=>done('ERR '+e));","args":[],"newSandbox":True}).get("value")
fails=0
def check(n,ok,extra=""):
    global fails; fails+=not ok; print("PASS" if ok else "FAIL",n,extra,flush=True)
try:
    m=M(); m.cmd("WebDriver:NewSession",{}); m.cmd("Marionette:SetContext",{"value":"chrome"}); m.cmd("WebDriver:SetTimeouts",{"script":20000})
    info=m.js("""const {AddonManager}=ChromeUtils.importESModule("resource://gre/modules/AddonManager.sys.mjs");
      let a; for(let i=0;i<60;i++){a=await AddonManager.getAddonByID("sender-guard@geekendzone.com"); if(a?.isActive)break; await new Promise(r=>setTimeout(r,150));}
      await new Promise(r=>setTimeout(r,1500)); return a?[a.version,a.isActive,a.userDisabled].join():"missing";""")
    check("add-on active after sideload",info=="1.0.0,true,false",info)
    SEND="""const sleep=t=>new Promise(r=>setTimeout(r,t)); const wait=async f=>{for(let i=0;i<80;i++){const v=await f();if(v)return v;await sleep(100)}return null};
      const {MailServices}=ChromeUtils.importESModule("resource:///modules/MailServices.sys.mjs");
      const f=Cc["@mozilla.org/messengercompose/composefields;1"].createInstance(Ci.nsIMsgCompFields); f.to="dest@example.net"; f.subject="SUBJ"; f.body="hello";
      const p=Cc["@mozilla.org/messengercompose/composeparams;1"].createInstance(Ci.nsIMsgComposeParams); p.composeFields=f; p.identity=MailServices.accounts.getIdentity("id1"); p.type=Ci.nsIMsgCompType.New; p.format=Ci.nsIMsgCompFormat.HTML;
      MailServices.compose.OpenComposeWindowWithParams(null,p);
      const cw=await wait(()=>{const w=Services.wm.getMostRecentWindow("msgcompose");return w&&!w.closed&&w.gMsgCompose&&w.composeEditorReady!==false&&w}); if(!cw)return "no compose"; await sleep(1200);
      cw.goDoCommand("cmd_sendNow"); 
      const find=()=>{for(const w of Services.wm.getEnumerator(null)){const b=w.document.querySelector("browser[src*='choose.html'], #requestFrame"); const bb=b||[...w.document.querySelectorAll("browser")].find(x=>x.currentURI?.spec.endsWith("choose.html")); if(bb&&bb.currentURI?.spec.endsWith("choose.html"))return [w,bb];}return null};
      const hit=await wait(find); if(!hit)return "no chooser"; await sleep(700);
      const [pw,br]=hit; const actor=async code=>{const {SpecialPowersLike}={};return null};
    """
    globals()["SEND"]=SEND
    def run(kind):
        n=len(mails)
        r=m.js(SEND.replace("SUBJ",kind)+"return 'chooser '+pw.outerWidth+'x'+pw.outerHeight;")
        held=len(mails)==n
        check(f"[{kind}] chooser opens and send is held",str(r).startswith("chooser") and held,str(r))
        FR="""const sleep=t=>new Promise(r=>setTimeout(r,t)); let br; for(const w of Services.wm.getEnumerator(null))for(const x of w.document.querySelectorAll("browser"))if(x.currentURI?.spec.endsWith("choose.html"))br=x; if(!br)return null;
          const fs=c=>new Promise(r=>{const n="sg"+Math.random(); br.messageManager.addMessageListener(n,e=>r(e.data)); br.messageManager.loadFrameScript("data:,"+encodeURIComponent("sendAsyncMessage('"+n+"',(()=>{"+c+"})())"),false); setTimeout(()=>r("frame timeout"),4000)});"""
        labels=m.js(FR+"return await fs(`const d=content.document; return JSON.stringify([d.activeElement.tagName,d.documentElement.scrollHeight+'/'+content.innerHeight,...[...d.querySelectorAll('button')].map(b=>b.innerText.replace(/\\\\n/g,' | '))])`);")
        print("   ",labels)
        check(f"[{kind}] chooser lists both addresses, nothing focused",labels and "one@example.com" in labels and "two@example.org" in labels and labels.startswith('["BODY"'))
        if kind=="cancel":
            shot=m.js(FR+"""const bm=await br.browsingContext.currentWindowGlobal.drawSnapshot(null,1.5,"white"); const c=br.ownerDocument.createElementNS("http://www.w3.org/1999/xhtml","canvas"); c.width=bm.width;c.height=bm.height;c.getContext("2d").drawImage(bm,0,0); return c.toDataURL();""")
            open("/tmp/sg-shot.txt","w").write(str(shot))
        if kind!="closed":
            sel="#cancel" if kind=="cancel" else f"[data-email='{kind}']"
            m.js(FR+f"await fs(`content.setTimeout(()=>content.document.querySelector(\"{sel}\").click(),50); return 1`);")
        m.cmd("Marionette:SetContext",{"value":"chrome"})
        hc=m.cmd("WebDriver:GetWindowHandles")
        hc=hc if isinstance(hc,list) else hc["value"]
        for h in hc:
            try:
                m.cmd("WebDriver:SwitchToWindow",{"handle":h}); 
                if m.js("return document.documentElement.getAttribute('windowtype')")=="mail:3pane": break
            except RuntimeError: pass
        if kind=="closed":
            m.js("for(const w of Services.wm.getEnumerator(null)){if([...w.document.querySelectorAll('browser')].some(x=>x.currentURI?.spec.endsWith('choose.html')))w.close()}")
        time.sleep(3)
        if kind in("cancel","closed"):
            st=m.js("const w=Services.wm.getMostRecentWindow('msgcompose'); const s=w?('open locked='+w.gWindowLocked):'gone'; if(w){w.gContentChanged=false; w.gMsgCompose.bodyModified=false; w.close();} return s;")
            check(f"[{kind}] nothing sent, message still open",len(mails)==n and str(st).startswith("open"),st)
        else:
            if kind.startswith("two"):
                st=m.js("const w=Services.wm.getMostRecentWindow('msgcompose'); if(!w)return 'gone'; const h=w.GetCurrentEditor().document.body.innerHTML; return [w.document.getElementById('msgIdentity').value,'one='+h.includes('SIG-ONE'),'two='+h.includes('SIG-TWO'),'locked='+w.gWindowLocked].join();")
                check(f"[{kind}] switched, not sent, signature swapped",len(mails)==n and "two@example.org" in st and st.endswith("one=false,two=true,locked=false"),st)
                m.js("Services.wm.getMostRecentWindow('msgcompose').goDoCommand('cmd_sendNow')"); time.sleep(3)
            got=mails[n:]; 
            if not got: check(f"[{kind}] sent",False); return
            env,b=got[0]; fr=[l for l in b.splitlines() if l.startswith("From:")][0]
            check(f"[{kind}] exactly one mail, From and envelope match",len(got)==1 and kind in fr and kind in env,f"{fr} / {env}")
            want="SIG-ONE" if kind.startswith("one") else "SIG-TWO"; other="SIG-TWO" if want=="SIG-ONE" else "SIG-ONE"
            check(f"[{kind}] signature follows the address",want in b and other not in b)
    for k in ("cancel","closed","two@example.org","one@example.com"): run(k)
finally:
    print("fails",fails)
    subprocess.run("pkill -f -- '--profile .*/sgtest'",shell=True)
    time.sleep(1.5); print((P/"log.txt").read_text()[-600:] if fails else ""); shutil.rmtree(P,ignore_errors=True)
