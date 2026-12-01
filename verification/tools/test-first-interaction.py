#!/usr/bin/env python3
"""Regression tests for the Stage 2 first-interaction throttle correction.

The actual project HTML, CSS and JavaScript are loaded into Chromium through
Playwright page.set_content. No network or local HTTP server is used.
"""
from __future__ import annotations
import argparse, base64, hashlib, json, re, zipfile
from pathlib import Path
from typing import Any
from playwright.sync_api import sync_playwright


def build_html(root: Path, adapter: str) -> str:
    html = (root / "index.html").read_text(encoding="utf-8")
    styles = []
    for href in re.findall(r'<link rel="stylesheet" href="([^"]+)">', html):
        styles.append((root / href).read_text(encoding="utf-8"))
        html = html.replace(f'<link rel="stylesheet" href="{href}">', "")
    scripts = re.findall(r'<script src="([^"]+)" defer></script>', html)
    for src in scripts:
        html = html.replace(f'<script src="{src}" defer></script>', "")
    inline = []
    for src in scripts:
        source = adapter if src == "sakuga-feedback.js" else (root / src).read_text(encoding="utf-8")
        inline.append(f"/* source: {src} */\n{source}\n//# sourceURL={src}")
    style_text = "\n".join(styles)
    script_text = "\n".join(inline)
    html = html.replace("</head>", f"<style>{style_text}</style></head>")
    html = html.replace("</body>", f"<script>{script_text}</script></body>")
    return html


INSTRUMENT = r"""() => {
  window.__fxCalls = Object.create(null);
  for (const name of ['burst','puff','sfx','ring','kira','wob','lines','ticks']) {
    const original = SakugaFX[name];
    SakugaFX[name] = function(...args) {
      window.__fxCalls[name] = (window.__fxCalls[name] || 0) + 1;
      return original.apply(this,args);
    };
  }
  window.__nativeEvents = [];
  for (const type of ['bouquet:state','peony:state','violet:state','flower:state']) {
    addEventListener(type, e => window.__nativeEvents.push({type, detail:e.detail || null}));
  }
  const nativeNow = performance.now.bind(performance);
  let forced = null;
  Object.defineProperty(performance,'now',{configurable:true,value:()=>forced === null ? nativeNow() : forced});
  window.__forceTime = t => { forced = t; };
  window.__restoreTime = () => { forced = null; };
}"""


def instrument(page): page.evaluate(INSTRUMENT)

def calls(page): return page.evaluate("({...window.__fxCalls})")


def canvas_hashes(page):
    rows = page.evaluate("""() => [...document.querySelectorAll('canvas:not(.sakuga-fx)')].map(c => ({
      id:c.id,width:c.width,height:c.height,png:c.toDataURL('image/png')}))""")
    return {r["id"]:{"sha256_png":hashlib.sha256(base64.b64decode(r["png"].split(",",1)[1])).hexdigest(),
                      "width":r["width"],"height":r["height"]} for r in rows}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--project-root',type=Path,required=True)
    ap.add_argument('--baseline-zip',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--screenshots',type=Path,required=True)
    args=ap.parse_args(); root=args.project_root.resolve()
    args.output.parent.mkdir(parents=True,exist_ok=True); args.screenshots.mkdir(parents=True,exist_ok=True)
    patched=(root/'sakuga-feedback.js').read_text(encoding='utf-8')
    with zipfile.ZipFile(args.baseline_zip) as z:
        original=z.read('THE_FLOWERS_PROJECT_SAKUGA_VFX/sakuga-feedback.js').decode('utf-8')
    result={"browser":"Chromium 144 (Playwright)","method":"Actual project HTML/CSS/JS loaded through page.set_content",
            "tests":[],"page_errors":[],"console_errors":[]}

    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        def new_page(adapter, reduced='no-preference'):
            context=browser.new_context(viewport={"width":1440,"height":900},reduced_motion=reduced)
            page=context.new_page()
            page.on('pageerror',lambda e:result['page_errors'].append(str(e)))
            page.on('console',lambda m:result['console_errors'].append(m.text) if m.type=='error' else None)
            page.set_content(build_html(root,adapter),wait_until='load',timeout=90000)
            return context,page

        # Both builds render all flowers in the same reduced-motion baseline state.
        old_context,old_page=new_page(original,'reduce')
        new_context,page=new_page(patched,'reduce')
        old_page.wait_for_timeout(250); page.wait_for_timeout(250)
        old_hash=canvas_hashes(old_page); new_hash=canvas_hashes(page)
        expected=json.loads((root/'verification/logs/stage2-16-canvas-pixel-regression.json').read_text())['canvas_details']
        matching=[k for k in old_hash if old_hash.get(k)==new_hash.get(k)]
        matches_expected=all(k in new_hash and new_hash[k]['sha256_png']==v['sha256_png'] for k,v in expected.items())
        pixel_pass=len(old_hash)==16 and len(new_hash)==16 and len(matching)==16 and matches_expected
        result['tests'].append({"name":"16 flower canvases remain pixel-identical to the immutable Stage 2 baseline",
          "status":"PASS" if pixel_pass else "FAIL","viewport":"1440x900","reduced_motion":"reduce",
          "baseline_count":len(old_hash),"patched_count":len(new_hash),"matching_count":len(matching),
          "matches_recorded_stage2_png_hashes":matches_expected,"canvas_details":new_hash})

        # Original Stage 2: use a 1 ms performance timestamp to exercise the cold-start boundary.
        old_context.close()
        old_context, old_page = new_page(original, 'no-preference')
        instrument(old_page)
        old_page.evaluate("window.__forceTime(1); document.getElementById('replay-hero').click(); window.__restoreTime();")
        old_result=old_page.evaluate("({calls:window.__fxCalls,native:window.__nativeEvents.filter(e=>e.type==='bouquet:state').length})")
        old_reproduced=not old_result['calls'].get('burst') and not old_result['calls'].get('puff') and not old_result['calls'].get('sfx') and old_result['native']==1
        result['tests'].append({"name":"Unmodified ZIP reproduces the reported initial throttle suppression","status":"PASS" if old_reproduced else "FAIL",
          "performance_now_ms":1,"observed":old_result,"native_action_preserved":old_result['native']==1})
        old_context.close()

        # The patched pixel-comparison page started with reduced motion enabled.
        instrument(page)
        # Reduced motion from initial load: native action still works, no effects are created.
        page.evaluate("window.__forceTime(1); document.getElementById('replay-hero').click(); window.__restoreTime();")
        initial_reduce=page.evaluate("({calm:SakugaFX.calm,canvas:!!document.querySelector('canvas.sakuga-fx'),calls:window.__fxCalls,native:window.__nativeEvents.filter(e=>e.type==='bouquet:state').length})")
        reduce_initial_pass=initial_reduce['calm'] and not initial_reduce['canvas'] and not initial_reduce['calls'] and initial_reduce['native']==1
        result['tests'].append({"name":"Initial reduced motion suppresses VFX but preserves native Replay","status":"PASS" if reduce_initial_pass else "FAIL","observed":initial_reduce})
        new_context.close()

        # Fresh no-preference context for the first eligible visual interaction.
        new_context, page = new_page(patched, 'no-preference')
        instrument(page)
        # First eligible Replay after no-preference: move the native control into view
        # without smooth-scroll delay, then exercise the timestamp=1ms cold-start edge.
        page.evaluate("() => { document.documentElement.style.scrollBehavior='auto'; document.getElementById('replay-hero').scrollIntoView({block:'center',behavior:'instant'}); }")
        page.evaluate("window.__forceTime(1); document.getElementById('replay-hero').click(); window.__restoreTime();")
        first=page.evaluate("({calls:window.__fxCalls,native:window.__nativeEvents.filter(e=>e.type==='bouquet:state').length,calm:SakugaFX.calm})")
        first_pass=first['calls'].get('burst')==1 and first['calls'].get('puff')==1 and first['calls'].get('sfx')==1 and first['native']==1 and not first['calm']
        page.wait_for_timeout(45)
        page.screenshot(path=str(args.screenshots/'first-replay-don-desktop.png'))
        result['tests'].append({"name":"First eligible Replay immediately triggers burst, puff and DON","status":"PASS" if first_pass else "FAIL",
          "performance_now_ms":1,"observed":first,"screenshot":"verification/screenshots/throttle-fix/first-replay-don-desktop.png"})

        # Rapid repeats: visuals coalesce; native events must still fire for every click.
        for t in [18,35,52,69,86]:
            page.evaluate("t=>{window.__forceTime(t);document.getElementById('replay-hero').click();window.__restoreTime();}",t)
        rapid=page.evaluate("({calls:window.__fxCalls,native:window.__nativeEvents.filter(e=>e.type==='bouquet:state').length})")
        rapid_pass=rapid['calls'].get('burst')==1 and rapid['calls'].get('puff')==1 and rapid['calls'].get('sfx')==1 and rapid['native']==6
        page.evaluate("window.__forceTime(250);document.getElementById('replay-hero').click();window.__restoreTime();")
        after_visual=page.evaluate("window.__fxCalls")
        visual_throttle_pass=after_visual.get('burst')==2 and after_visual.get('puff')==2 and after_visual.get('sfx')==1
        page.evaluate("window.__forceTime(902);document.getElementById('replay-hero').click();window.__restoreTime();")
        after_letter=page.evaluate("window.__fxCalls")
        letter_throttle_pass=after_letter.get('sfx')==2
        result['tests'].append({"name":"Rapid-click coalescing and visual/lettering throttle intervals remain effective","status":"PASS" if rapid_pass and visual_throttle_pass and letter_throttle_pass else "FAIL",
          "rapid_phase":rapid,"after_visual_interval":after_visual,"after_lettering_interval":after_letter})

        # 45 native controls + 15 resume paths in a single in-page pass.
        coverage=page.evaluate("""() => {
          const ids=[...document.querySelectorAll('button[id]')].filter(b =>
            ['replay-hero','pause-toggle','palette-toggle'].includes(b.id) || /-(replay|pause|palette)$/.test(b.id)).map(b=>b.id);
          const kind=id=>id==='replay-hero'?'replay':id==='pause-toggle'?'pause':id==='palette-toggle'?'palette':id.split('-').at(-1);
          const nativeOk=(id,evs)=>{
            if(['replay-hero','pause-toggle','palette-toggle'].includes(id)) return evs.some(e=>e.type==='bouquet:state');
            if(id.startsWith('peony-')) return evs.some(e=>e.type==='peony:state');
            if(id.startsWith('violet-')) return evs.some(e=>e.type==='violet:state');
            const study=id.slice(0,-(kind(id).length+1));
            return evs.some(e=>e.type==='flower:state' && e.detail?.id===study);
          };
          const records=[]; let time=2000;
          for(const id of ids){
            const beforeEvents=__nativeEvents.length, before={...__fxCalls};
            __forceTime(time); document.getElementById(id).click(); __restoreTime(); time+=240;
            const evs=__nativeEvents.slice(beforeEvents), after=__fxCalls, k=kind(id), b=document.getElementById(id);
            let effects=false, state=nativeOk(id,evs);
            if(k==='replay') effects=(after.burst||0)-(before.burst||0)===1 && (after.puff||0)-(before.puff||0)===1;
            else if(k==='palette') effects=(after.ring||0)-(before.ring||0)===1 && (after.kira||0)-(before.kira||0)===1;
            else effects=b.getAttribute('aria-pressed')==='true' && (after.wob||0)-(before.wob||0)===1 && (after.ring||0)-(before.ring||0)===1;
            records.push({id,kind:k,native:state,effects});
          }
          const resumes=[];
          for(const id of ids.filter(id=>kind(id)==='pause')){
            const beforeEvents=__nativeEvents.length,before={...__fxCalls},b=document.getElementById(id);
            __forceTime(time);b.click();__restoreTime();time+=240;
            const evs=__nativeEvents.slice(beforeEvents),after=__fxCalls;
            resumes.push({id,native:nativeOk(id,evs)&&b.getAttribute('aria-pressed')==='false',effects:(after.lines||0)-(before.lines||0)===1&&(after.ticks||0)-(before.ticks||0)===1});
          }
          return {count:ids.length,counts:{replay:ids.filter(id=>kind(id)==='replay').length,pause:ids.filter(id=>kind(id)==='pause').length,palette:ids.filter(id=>kind(id)==='palette').length},records,resumes,
            nativePass:records.length===45&&records.every(r=>r.native),effectPass:records.length===45&&records.every(r=>r.effects),resumePass:resumes.length===15&&resumes.every(r=>r.native&&r.effects),nativeEvents:__nativeEvents.length,calls:__fxCalls};
        }""")
        coverage_pass=coverage['count']==45 and coverage['nativePass'] and coverage['effectPass'] and coverage['resumePass']
        result['tests'].append({"name":"45 native Replay/Pause/Palette controls plus 15 Pause-to-Resume paths","status":"PASS" if coverage_pass else "FAIL","details":coverage})

        # Dynamic reduced motion, then explicit restart only on next interaction.
        page.evaluate("window.__forceTime(31000);document.getElementById('replay-hero').click();window.__restoreTime();")
        page.wait_for_timeout(55)
        calls_before_reduce=page.evaluate("({...window.__fxCalls})")
        page.emulate_media(reduced_motion='reduce'); page.wait_for_timeout(650)
        cleared=page.evaluate("""() => {const c=document.querySelector('canvas.sakuga-fx');let alpha=0;if(c){const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;for(let i=3;i<d.length;i+=4)if(d[i])alpha++;}
          return {calm:SakugaFX.calm,alpha,scale:document.getElementById('replay-hero').style.scale,clock:SakugaFX.now};}""")
        page.wait_for_timeout(100); cleared['clock_after_wait']=page.evaluate('SakugaFX.now')
        dynamic_clear=cleared['calm'] and cleared['alpha']==0 and cleared['scale']=='' and cleared['clock']==cleared['clock_after_wait']
        page.emulate_media(reduced_motion='no-preference');page.wait_for_timeout(650)
        no_auto=calls(page)==calls_before_reduce
        # Capture the first explicit post-reduction action on mobile after the canvas was cleared.
        page.set_viewport_size({"width":390,"height":844})
        page.evaluate("() => { document.documentElement.style.scrollBehavior='auto'; document.getElementById('replay-hero').scrollIntoView({block:'center',behavior:'instant'}); }")
        page.evaluate("window.__forceTime(33000);document.getElementById('replay-hero').click();window.__restoreTime();")
        restart_calls=page.evaluate('window.__fxCalls')
        restart=restart_calls.get('burst',0)==calls_before_reduce.get('burst',0)+1
        mobile_don_pass=restart_calls.get('sfx',0)==calls_before_reduce.get('sfx',0)+1
        page.wait_for_timeout(45)
        page.screenshot(path=str(args.screenshots/'first-replay-don-mobile.png'))
        result['tests'].append({"name":"Dynamic reduced motion clears VFX/spring; no auto-restart; next explicit mobile Replay restores feedback and DON","status":"PASS" if dynamic_clear and no_auto and restart and mobile_don_pass else "FAIL",
          "clear_state":cleared,"no_auto_restart":no_auto,"calls_after_next_interaction":restart_calls,
          "mobile_viewport":"390x844","mobile_DON":mobile_don_pass,"screenshot":"verification/screenshots/throttle-fix/first-replay-don-mobile.png"})

        # Let the active effects and spring settle, then check the Sakuga clock itself is idle.
        page.wait_for_timeout(1450)
        idle_start=page.evaluate('SakugaFX.now');page.wait_for_timeout(140);idle_end=page.evaluate('SakugaFX.now')
        idle_pass=idle_start==idle_end
        result['tests'].append({"name":"Sakuga effect clock stops advancing after all transients settle","status":"PASS" if idle_pass else "FAIL","now_before":idle_start,"now_after":idle_end})

        # Inject failure after native listener is installed; native action remains independent.
        page.evaluate("() => { SakugaFX.burst = function() { throw new Error('intentional test fault'); }; }")
        before_native=page.evaluate("window.__nativeEvents.filter(e=>e.type==='bouquet:state').length")
        page.evaluate("window.__forceTime(40000);document.getElementById('replay-hero').click();window.__restoreTime();")
        after_native=page.evaluate("window.__nativeEvents.filter(e=>e.type==='bouquet:state').length")
        error_pass=after_native==before_native+1
        result['tests'].append({"name":"VFX failure does not delay or suppress native Replay action","status":"PASS" if error_pass else "FAIL","native_events_before":before_native,"native_events_after":after_native})

        new_context.close();browser.close()

    # Protected source must remain byte-identical to the uploaded Stage 2 ZIP.
    protected=['engine.js','bouquet.js','studies.js','experiments.js','flower-explorer.js','cover.js','peony.js','violet.js','apple.css','studies.css','styles.css']
    protected += sorted(str(p.relative_to(root)) for p in (root/'flowers').rglob('*') if p.is_file())
    with zipfile.ZipFile(args.baseline_zip) as z:
        protected_records=[]
        for rel in protected:
            baseline_bytes=z.read(f'THE_FLOWERS_PROJECT_SAKUGA_VFX/{rel}')
            current_bytes=(root/rel).read_bytes()
            protected_records.append({"file":rel,"identical":baseline_bytes==current_bytes})
    protected_pass=all(r['identical'] for r in protected_records)
    result['tests'].append({"name":"Protected renderer/engine/generative/artwork sources remain byte-identical to Stage 2 ZIP","status":"PASS" if protected_pass else "FAIL","files_checked":len(protected_records),"records":protected_records})

    failures=[t for t in result['tests'] if t['status']!='PASS']
    result['summary']={"tests_run":len(result['tests']),"tests_passed":len(result['tests'])-len(failures),"tests_failed":len(failures),
      "page_errors":len(result['page_errors']),"console_errors":len(result['console_errors']),
      "status":"PASS" if not failures and not result['page_errors'] and not result['console_errors'] else "FAIL"}
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result['summary'],indent=2))
    if failures: print(json.dumps(failures,indent=2))
    return 0 if result['summary']['status']=='PASS' else 1

if __name__=='__main__': raise SystemExit(main())
