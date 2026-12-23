"""Offline Chrome regression for the two late-search lab editions."""
import argparse
import re
from pathlib import Path
import json
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright,expect
from bench.files import save,sha


def exercise(browser,file,live,shots):
    context=browser.new_context(viewport=dict(width=1366,height=920),offline=True,
                                reduced_motion="reduce",accept_downloads=True)
    page=context.new_page()
    errors=[]
    page.on("pageerror",lambda err:errors.append(str(err)))
    page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" else None)
    page.set_default_timeout(120000)
    page.goto(file.resolve().as_uri(),timeout=180000)
    q=lambda k:page.locator("#"+k)
    click=lambda k:q(k).click()
    # Wait on the visible completion status. Playwright's polling eval is blocked by the lab CSP.
    expect(q("check")).to_have_text(re.compile(r"^(✓ |Verification failed)"),timeout=180000)
    assert page.evaluate("ready"),(errors,q("notice").inner_text())
    assert page.evaluate("usingLive")==live
    count=page.evaluate("DATA.cases.reduce((s,c)=>s+Object.values(c.arms).reduce((n,row)=>n+row.tape.length,0),0)")
    assert f"{count:,}" in q("check").inner_text()
    assert page.evaluate("c.id===DATA.start && !!c.options[c.focus]")
    expect(q("reason")).to_have_text("A different exit")
    initial=page.evaluate("trigger")
    assert initial>=5 and q("time").input_value()==str(initial)
    assert q("observations").locator(".tile.match").count()==1
    earlier=int(q("observations").locator(".tile.match").get_attribute("data-at"))
    assert earlier<initial-1
    if shots and live:
        shots.mkdir(exist_ok=True,parents=True)
        page.screenshot(path=shots/"desktop.png")
    q("observations").locator(".tile.match").click()
    assert q("time").input_value()==str(earlier)
    click("fourth")
    assert int(q("time").input_value())<=initial and q("phase").inner_text().startswith("4 / 5")
    click("split")
    assert q("time").input_value()==str(initial)
    assert "one turn" in q("explanation").inner_text()
    click("end")
    assert q("impact").is_visible()
    click("turn")
    page.keyboard.press("ArrowLeft")
    assert q("time").input_value()==str(initial-1)
    page.keyboard.press("ArrowRight")
    assert q("time").input_value()==str(initial)
    q("case").select_option(index=0)
    assert page.evaluate("c.group===2851 && c.panel==='PARALLAX'")
    q("against").select_option("C0")
    assert page.evaluate("focus()==='CL' && trigger===divergence && trigger>0")
    click("turn")
    click("home")
    q("speed").select_option("4")
    click("play")
    expect(q("time")).not_to_have_value("1",timeout=15000)
    click("play")
    assert not page.evaluate("timer")
    count_options=q("case").locator("option").count()
    # Exercise every drawer and compare every selected split with direct tape comparison.
    # Use DOM selection events for the complete catalogue and Playwright for individual controls.
    alternatives=page.evaluate("""() => {
        let count=0;
        for(let i=0;i<DATA.cases.length;i++) {
            $('case').selectedIndex=i;
            $('case').dispatchEvent(new Event('change'));
            if (!$('fork').hidden) {
                demand($('alternatives').childElementCount===4,"wrong number of alternatives");
                count+=4;
            }
            const a=world.frames[focus()], b=world.frames[left()];
            const entry=c.turns?.[focus()];
            if(entry){
                demand(a[trigger-1].reason==='late' && entry.first===trigger-1, "matched trigger");
                demand(+document.querySelector('#observations .match').dataset.at===entry.prior_move,
                     "match location");
                demand(a.findIndex(f=>(parseInt(f.state.slice(38,40),16)&7)===4)===entry.fourth,"fourth move");
            }
            let first=0;
            for(let j=0;j<Math.min(a.length,b.length);j++)if(a[j].a!==b[j].a){first=j+1;break;}
            demand(first===divergence&&(first===0)===$("split").disabled,"divergence");
            $('end').click();
            demand($("time").value===$("max").textContent&&!$("impact").hidden,"outcome");
        }
        return count;
    }""")
    q("case").select_option(value=page.evaluate("DATA.start"))
    q("base").select_option("M")
    q("against").select_option("MF")
    assert page.evaluate("focus()")=="ML"
    q("base").select_option("C")
    for comparator in ("C1","C2","C0","M0","MX","ML","MF","M1","CX","CF"):
        q("against").select_option(comparator)
        assert page.evaluate("left()")==comparator
    click("turn")
    assert page.evaluate("""() => {
        const a=world.frames.CL,b=world.frames.CF;
        return a.findIndex(x=>x.a!==x.b)===b.findIndex(x=>x.a!==x.b) &&
               a[trigger-1].reason===b[trigger-1].reason;
    }""")
    q("against").select_option("CX")
    click("maps")
    assert q("fork").is_hidden()
    click("maps")
    click("contrast")
    expect(q("contrast")).to_have_attribute("aria-pressed","true")
    click("contrast")
    click("guide")
    assert q("lesson").is_visible()
    click("guide")
    if live:
        click("record")
        assert q("edit").is_hidden()
        click("live")
        click("shuffle")
        coords=page.evaluate("""() => {
            const svg=document.querySelector('#after svg');
            for(let y=1;y<12;y++)for(let x=1;x<12;x++)if(c.walls[y][x]==='#'){
              const p=new DOMPoint(24*x+12,24*y+12).matrixTransform(svg.getScreenCTM());
              return [p.x,p.y];
            }
        }""")
        page.mouse.click(*coords)
        assert page.evaluate("edit.open.length===1&&edit.shuffle===1")
        assert q("fork").is_hidden()
    else:
        assert q("live").is_disabled() and q("edit").is_hidden()
    click("next")
    before=page.evaluate("JSON.stringify(snapshot())")
    with TemporaryDirectory() as temp:
        path=Path(temp)/"snapshot.json"
        with page.expect_download() as received:
            click("save")
        received.value.save_as(path)
        q("case").select_option(index=1)
        q("file").set_input_files(path)
        expect(q("notice")).to_contain_text("Snapshot restored")
        assert page.evaluate("JSON.stringify(snapshot())")==before
        data=json.loads(path.read_bytes())
        data["state"]["tapes"][0][0][0]^=1
        path.write_text(json.dumps(data),encoding="utf8")
        q("file").set_input_files(path)
        expect(q("notice")).to_contain_text("Checksum mismatch")
        def signed(payload,expected):
            payload["sha256"]=page.evaluate("s=>sha(JSON.stringify(s))",payload["state"])
            path.write_text(json.dumps(payload),encoding="utf8")
            q("file").set_input_files(path)
            expect(q("notice")).to_contain_text(expected)
            assert page.evaluate("JSON.stringify(snapshot())")==before
        signed(data,"Replay mismatch")
        data={"state":json.loads(before)}
        data["state"]["edit"]["future"]=[3]*5
        signed(data,"Invalid edits")
        if live:
            data={"state":json.loads(before)}
            data["state"]["edit"]["open"]*=2
            signed(data,"Invalid opening")
    if live:
        click("undo")
    panels=q("panel").locator("option").count()
    conditions=q("regime").locator("option").count()
    if panels:
        for i in range(panels):
            q("panel").select_option(index=i)
            for j in range(conditions):
                q("regime").select_option(index=j)
                assert q("resultsTable").locator("tbody tr").count()==11
                assert q("pairs").locator("strong").count()==3
                assert q("forest").locator(".axis").count()==7
                assert page.evaluate("""() => {
                    const pair=DATA.results[+$('panel').value].paired[$('regime').value];
                    return pair.rescues+pair.losses+pair.ties===pair.n&&pair.late>=pair.rescues+pair.losses
                        && pair.true_returns<=pair.late&&pair.blocked<=pair.late;
                }""")
            assert q("gates").locator("tbody tr").count()==16
        q("panel").select_option(index=0)
        q("regime").select_option(index=0)
    event_count=page.evaluate("DATA.cases.reduce((a,v)=>a+Object.keys(v.turns||{}).length,0)")
    if event_count:
        click("browse")
        rows=q("eventRows").locator("tbody tr")
        assert rows.count()==event_count
        q("eventGroup").fill("#5201")
        filtered=rows.locator("button").all_text_contents()
        assert filtered and set(filtered)=={"#5201"}
        q("eventGroup").fill("999999")
        assert rows.count()==0
        q("eventGroup").fill("")
        assert rows.count()==event_count
        for panel,group,move in (("confirm",5201,19),("confirm",3767,32),("confirm",1521,38),
                                 ("repeat",186,37),("repeat",2897,39)):
            page.evaluate("key => location.hash=key",f"{panel}-{group}-structured-CL")
            expect(q("origin")).to_contain_text("#"+str(group))
            assert page.evaluate("[focus(),left(),trigger]")==["CL","CX",move]
        page.evaluate("() => {location.hash='';}")
        click("browse")
        for kind in ("lost","rescued","forward","blocked","timeout","finish"):
            q("eventType").select_option(kind)
            n=page.evaluate("""kind=>DATA.cases.flatMap(c=>Object.values(c.turns||{})).filter(t=>({
                lost:t.prior>t.won,rescued:t.prior<t.won,forward:!t.physical,
                blocked:t.blocked,timeout:!t.won&&!t.prior,finish:t.won&&t.prior
            })[kind]).length""",kind)
            assert rows.count()==n
            if n:
                rows.first.locator("button").click()
                if kind in ("lost","rescued"):
                    assert q("title").inner_text()==("Lost route" if kind=="lost" else "Rescued route")
                    click("end")
                    assert ("timed out" if kind=="lost" else "Only late search") in q("impact").inner_text()
                if kind=="forward":
                    assert "different cell" in q("forknote").inner_text()
        q("eventType").select_option("")
        q("eventArm").select_option("ML")
        q("eventPanel").select_option("Confirmation")
        if rows.count():
            rows.first.locator("button").click()
            assert page.evaluate("focus()==='ML'&&c.panel==='Confirmation'&&left()==='MX'")
        q("eventArm").select_option("")
        q("eventPanel").select_option("")
        q("catalogueName").click()
    q("case").select_option(value=page.evaluate("DATA.start"))
    if panels:
        q("gates").locator("..").locator("summary").click()
    if q("turn").is_enabled():
        click("turn")
    widths=[320,360,390,420,560,700,800,960,1050,1100,1280,1440]
    if event_count:
        click("browse")
        # Keep the first visible event in view on the narrowest sizes.
        q("eventType").select_option("rescued")
    for w in widths:
        page.set_viewport_size(dict(width=w,height=850))
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),w
        if panels and w<=980:
            for name in ("gates","resultsTable","eventRows"):
                if name=="eventRows" and not event_count:
                    continue
                assert q(name).evaluate("""box => box.clientWidth>0 &&
                    box.scrollWidth<=box.clientWidth+1 && [...box.querySelectorAll('tbody tr:first-child td')].every(
                    cell => cell.clientWidth>0 && cell.scrollWidth<=cell.clientWidth+1)"""),(name,w)
                if w==390 and shots and live:
                    q(name).locator("tbody tr").first.screenshot(path=shots/(name+".png"))
        if w==390 and shots and live:
            page.screenshot(path=shots/"phone.png",full_page=True)
    assert page.evaluate("document.querySelectorAll('script[src], link[href], img[src]').length===0")
    assert not errors,errors
    context.close()
    return dict(sha256=sha(file),live=live,offline=True,cases=count_options,checks=count,
                widths=widths,panels=panels,conditions=conditions if panels else 0,
                compact_tables=[w for w in widths if w<=980] if panels else [],
                linked_examples=5 if event_count else 0,group_filter=bool(event_count),
                displayed_alternatives=alternatives,late_turns=event_count,console_errors=errors,
                snapshot="restored and compared, tamper and injected future rejected",
                wall_and_shuffle=live,play_pause=True,arrows=True,contrast=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--replay",type=Path,required=True)
    p.add_argument("--live",type=Path,required=True)
    p.add_argument("--shots",type=Path)
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    with sync_playwright() as engine:
        chrome=engine.chromium.launch(channel="chrome",headless=True)
        try:
            data=dict(browser=chrome.version,checks=[exercise(chrome,path,live,args.shots)
                                            for live,path in ((True,args.live),(False,args.replay))])
        finally:
            chrome.close()
    if args.out:
        save(args.out,data)
    print(data)
