"""Optional end-to-end Chrome checks for the actual exported files, disconnected."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright, expect
from bench.files import save, sha


def exercise(browser,path,live,folder):
    page = browser.new_page(viewport={"width":1440,"height":960},reduced_motion="reduce")
    page.context.set_offline(True)
    errors = []
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" else None)
    page.on("request",lambda req:errors.append(req.url) if req.url.startswith("http") else None)
    page.goto(path.resolve().as_uri())
    expect(page.locator("#check")).to_contain_text("matched" if live else "verified")
    def text(i):
        return page.locator("#"+i).inner_text()
    def value(i):
        return page.locator("#"+i).input_value()
    def click(i):
        page.locator("#"+i).click()
    def at(t):
        assert int(value("scrub"))==t
    def summary():
        return page.evaluate("JSON.stringify(snapshot())")
    def seek(t):
        page.locator("#scrub").evaluate("(el,v)=>{el.value=v;el.dispatchEvent(new Event('input'))}",str(t))
    case_ids = page.locator("#cases option").evaluate_all("items=>items.map(x=>x.value)")
    for id in case_ids:
        page.select_option("#cases",id)
        seek(60)
        assert page.locator(".map svg").count()==3
        assert all("Won" in text("bottom"+k) or "Timeout" in text("bottom"+k) for k in ("C0","M0","C1"))
    click("guide")
    assert page.locator("#lesson").is_visible()
    click("openLesson")
    click("diverge")
    at(1)
    click("next")
    at(2)
    click("prev")
    at(1)
    click("trigger")
    at(4)
    assert "North → West" in text("info") and "intervened" in text("reason")
    assert "Won · 60" in text("bottomC1") and "Timeout" in text("bottomC0")
    page.screenshot(path=folder/("live.png" if live else "replay.png"),full_page=True)
    alternatives = 0
    if page.locator("#results").is_visible():
        before = summary()
        click("results")
        for name in ("confirm","repeat"):
            page.select_option("#panel",name)
            for regime in ("structured","structured_row","structured_column","healthy","persistent",
                           "random","scene","transfer","missing"):
                page.select_option("#regime",regime)
                assert page.locator(".comparison").count()==5
                assert "REBOUND" in text("plot")
            page.select_option("#regime","structured")
            click("turns")
            assert value("auditPanel")==name
            target = 78 if name=="confirm" else 85
            assert page.locator("#branch option").count()==target
            assert page.locator("#branches svg").count()==4
            assert ("37 wins" if name=="confirm" else "76 wins") in text("bound")
            if name=="confirm":
                assert "move 9" in text("branchIntro")
                assert "#2521" in page.locator("#branch option:checked").inner_text()
                click("branchEnd")
                assert "Win · 32" in text("branches") and "Timeout · 60" in text("branches")
                page.screenshot(path=folder/"directions.png")
                click("branchStart")
                assert value("branchTime")=="9"
            for w in (320,390,720,860,1160):
                page.set_viewport_size({"width":w,"height":850})
                assert page.locator("#audit").evaluate("d=>d.scrollWidth<=d.clientWidth"),w
            page.set_viewport_size({"width":1440,"height":960})
            # Draw every branch through termination, where the renderer
            # independently checks the recorded pickup and success counts.
            page.evaluate("""() => {
                const picker=document.getElementById("branch");
                for(let i=0;i<picker.length;i++){
                    picker.selectedIndex=i;
                    picker.dispatchEvent(new Event("change"));
                    document.getElementById("branchEnd").click();
                }
            }""")
            alternatives += 4*target
            assert page.locator("#branchNext").is_disabled()
            click("branchPrev")
            assert int(value("branch"))==target-2
            click("branchNext")
            assert int(value("branch"))==target-1
            click("closeAudit")
        page.select_option("#regime","structured")
        page.screenshot(path=folder/"study.png")
        click("closeStudy")
        assert summary()==before
    page.keyboard.press("ArrowRight")
    at(5)
    page.keyboard.press("ArrowLeft")
    at(4)
    click("review")
    assert page.locator("#mapC1 svg").get_attribute("viewBox")=="0 0 100 100"
    click("review")
    assert page.locator("#mapC1 svg").get_attribute("viewBox")=="0 0 260 260"
    page.select_option("#focus","M0")
    assert "Guard off" in text("reason")
    click("restart")
    page.select_option("#speed","4")
    click("play")
    expect(page.locator("#scrub")).not_to_have_value("1")
    click("play")
    assert text("play").endswith("Play")
    click("contrast")
    if live:
        click("live")
        page.select_option("#threshold","6")
        assert "Timeout" in text("bottomC1")
        page.select_option("#threshold","2")
        assert "Won · 58" in text("bottomC1")
        click("shuffle")
        page.locator("#mapC1").click(position={"x":45,"y":45})
        if page.evaluate("edits.open.length===0"):
            pos = page.evaluate("""() => {for(let y=1;y<12;y++)for(let x=1;x<12;x++)
              if(run.walls[y][x]==='#')return [y,x]}""")
            b = page.locator("#mapC1").bounding_box()
            page.mouse.click(b["x"]+(pos[1]+.5)*b["width"]/13,b["y"]+(pos[0]+.5)*b["height"]/13)
        assert page.evaluate("edits.open.length===1 && edits.shuffle===1")
    else:
        assert page.locator("#live").is_hidden()
    seek(19)
    s = summary()
    with TemporaryDirectory() as temp:
        p = Path(temp)/"state.json"
        with page.expect_download() as download:
            click("export")
        download.value.save_as(p)
        click("restart")
        if live:
            click("undo")
        page.select_option("#cases",case_ids[1])
        page.set_input_files("#file",str(p))
        expect(page.locator("#status")).to_contain_text("restored")
        assert summary()==s
        obj = json.loads(p.read_text())
        obj["state"]["move"]=22
        p.write_text(json.dumps(obj))
        page.set_input_files("#file",str(p))
        expect(page.locator("#status")).to_contain_text("Checksum mismatch")
        assert summary()==s
        # Even a new checksum cannot substitute somebody else's future frames.
        obj["sha256"]=page.evaluate("o=>checksum(JSON.stringify(o))",obj["state"])
        p.write_text(json.dumps(obj))
        page.set_input_files("#file",str(p))
        expect(page.locator("#status")).to_contain_text("Snapshot mismatch")
        assert summary()==s
        obj["state"]=json.loads(s)
        obj["state"]["edits"]["future"]=["S","W","N"]
        obj["sha256"]=page.evaluate("o=>checksum(JSON.stringify(o))",obj["state"])
        p.write_text(json.dumps(obj))
        page.set_input_files("#file",str(p))
        expect(page.locator("#status")).to_contain_text("Unknown configuration")
        assert summary()==s
        if live:
            obj["state"]=json.loads(s)
            obj["state"]["edits"]["open"]*=2
            obj["sha256"]=page.evaluate("o=>checksum(JSON.stringify(o))",obj["state"])
            p.write_text(json.dumps(obj))
            page.set_input_files("#file",str(p))
            expect(page.locator("#status")).to_contain_text("Invalid opening")
            assert summary()==s
    click("guide")
    click("openLesson")
    sizes = [320,390,580,720,950,1024,1160,1280,1440]
    for w in sizes:
        page.set_viewport_size({"width":w,"height":850})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),w
        if live and w in (390,1280):
            page.screenshot(path=folder/f"viewer-{w}.png",full_page=True)
    if errors:
        raise AssertionError(errors)
    res = dict(sha256=sha(path),cases=len(case_ids),mode="live" if live else "recorded",
               check=text("check"),widths=sizes,offline=True,console_errors=errors,
               direction_continuations=alternatives,
               snapshot="round trip, checksum, recomputation and unexpected fields",
               duplicate_wall_rejected=live if live else None)
    page.close()
    return res


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--replay",type=Path)
    p.add_argument("--live",type=Path)
    p.add_argument("--report",type=Path)
    p.add_argument("--shots",type=Path,default=Path(".work/shots"))
    a = p.parse_args()
    if not a.replay and not a.live:
        p.error("provide at least one viewer")
    a.shots.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as app:
        browser=app.chromium.launch(channel="chrome",headless=True)
        try:
            data=dict(browser=browser.version,checks=[exercise(browser,path,live,a.shots)
                      for path,live in ((a.live,True),(a.replay,False)) if path])
            print(data)
            if a.report:
                save(a.report,data)
        finally:
            browser.close()


if __name__=="__main__":
    main()
