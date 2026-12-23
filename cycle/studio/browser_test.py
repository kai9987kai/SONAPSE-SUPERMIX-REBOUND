"""Offline Chrome regression for the two cycle lab editions."""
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
    page.goto(file.resolve().as_uri())
    q=lambda k:page.locator("#"+k)
    click=lambda k:q(k).click()
    expect(q("check")).to_have_text(re.compile(r"\d,\d{3}|Verification failed"),timeout=60000)
    assert page.evaluate("ready"),(errors,q("notice").inner_text())
    assert page.evaluate("usingLive")==live
    count=page.evaluate("DATA.cases.reduce((s,c)=>s+Object.values(c.arms).reduce((n,row)=>n+row.tape.length,0),0)")
    assert f"{count:,}" in q("check").inner_text()
    if page.evaluate("!!DATA.start"):
        assert page.evaluate("c.id===DATA.start && !!c.options[c.focus]")
        assert q("reason").inner_text()=="A–B–A–B detected"
    q("case").select_option(index=0)
    assert q("reason").inner_text()=="A–B–A–B detected"
    assert q("time").input_value()=="7"
    assert [x.split()[0] for x in q("observations").locator("strong").all_text_contents()]==list("ABAB")
    if shots and live:
        shots.mkdir(exist_ok=True,parents=True)
        page.screenshot(path=shots/"desktop.png",full_page=True)
    click("end")
    assert "Finished in 24" in q("after").inner_text() and "Timed out" in q("before").inner_text()
    assert "rescued" in q("impact").inner_text() and "60 → 24" in q("impact").inner_text()
    click("split")
    assert q("time").input_value()=="7" and q("impact").is_hidden()
    click("turn")
    page.keyboard.press("ArrowLeft")
    assert q("time").input_value()=="6"
    page.keyboard.press("ArrowRight")
    assert q("time").input_value()=="7"
    click("home")
    q("speed").select_option("4")
    click("play")
    expect(q("time")).not_to_have_value("1",timeout=15000)
    click("play")
    assert not page.evaluate("timer")
    count_options=q("case").locator("option").count()
    alternatives=0
    for i in range(count_options):
        q("case").select_option(index=i)
        if q("fork").is_visible():
            assert q("alternatives").locator(".option").count()==4
            alternatives+=4
        click("end")
        assert q("time").input_value()==q("max").inner_text()
        assert q("impact").is_visible()
        assert page.evaluate("""() => {
             const a=world.frames[focus()],b=world.frames[left()];
             let first=0;
             for(let j=0;j<Math.min(a.length,b.length);j++)if(a[j].a!==b[j].a){first=j+1;break;}
             return first===divergence && (first===0)===$("split").disabled;
        }""")
    q("case").select_option(index=0)
    q("base").select_option("M")
    q("against").select_option("MY")
    assert page.evaluate("focus()")== "MX"
    q("base").select_option("C")
    for comparator in ("C1","CY","C0","C2"):
        q("against").select_option(comparator)
        if comparator=="CY":
            assert q("split").is_disabled()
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
                assert q("resultsTable").locator("tbody tr").count()==9
                assert q("pairs").locator("strong").count()==3
                assert page.evaluate("""() => {
                    const pair=DATA.results[+$('panel').value].paired[$('regime').value];
                    return pair.rescues+pair.losses+pair.ties===pair.n&&pair.early>=pair.rescues+pair.losses
                        && pair.true_returns<=pair.early&&pair.blocked<=pair.early;
                }""")
            assert q("gates").locator("tbody tr").count()==13
        q("panel").select_option(index=0)
        q("regime").select_option(index=0)
    event_count=page.evaluate("DATA.cases.reduce((a,v)=>a+Object.keys(v.turns||{}).length,0)")
    if event_count:
        click("browse")
        rows=q("eventRows").locator("tbody tr")
        assert rows.count()==event_count
        for kind in ("lost","rescued","forward","blocked","timeout","finish"):
            q("eventType").select_option(kind)
            assert rows.count()>0
            if kind=="lost":
                assert rows.count()==1
                rows.first.locator("button").click()
                assert q("title").inner_text()=="Lost route"
                assert page.evaluate("c.group===1178 && c.regime==='healthy' && focus()==='CX'")
                click("end")
                assert "win was lost" in q("impact").inner_text()
            if kind=="forward":
                rows.first.locator("button").click()
                assert "different cells" in q("forknote").inner_text()
        q("eventType").select_option("")
        q("eventArm").select_option("MX")
        q("eventPanel").select_option("Confirmation")
        rows.first.locator("button").click()
        assert page.evaluate("focus()==='MX'&&c.panel==='Confirmation'&&left()==='M1'")
        q("eventArm").select_option("")
        q("eventPanel").select_option("")
        q("catalogueName").click()
    if panels:
        q("case").select_option(value=page.evaluate("DATA.start||DATA.cases[0].id"))
        q("gates").locator("..").locator("summary").click()
    if q("turn").is_enabled():
        click("turn")
    widths=[320,360,390,420,560,700,800,960,1050,1100,1280,1440]
    for w in widths:
        page.set_viewport_size(dict(width=w,height=850))
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),w
        if w==390 and shots and live:
            page.screenshot(path=shots/"phone.png",full_page=True)
    assert not errors,errors
    context.close()
    return dict(sha256=sha(file),live=live,offline=True,cases=count_options,checks=count,
                widths=widths,panels=panels,conditions=conditions if panels else 0,
                displayed_alternatives=alternatives,alternating_turns=event_count,console_errors=errors,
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
