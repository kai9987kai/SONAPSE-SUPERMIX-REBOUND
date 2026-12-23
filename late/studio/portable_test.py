"""Check the standalone JavaScript API and research figure in offline Chrome."""
import argparse
from base64 import b64encode
from pathlib import Path

from playwright.sync_api import sync_playwright
from bench.files import read, save, sha
from bench.independent import require
from late.common import HERE, REPORT

NATIVE=HERE/"native"
MODULE=NATIVE/"guard.wasm"
WRAPPER=NATIVE/"portable.mjs"
CASES=NATIVE/"guard-vectors.gz"
FIGURE=REPORT/"timing-limit.svg"

CHECK="""async ({source, code, vectors}) => {
    const raw = s => Uint8Array.from(atob(s),x=>x.charCodeAt(0));
    const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
    const {createGuard,rules}=await import(url);
    URL.revokeObjectURL(url);
    const module=new WebAssembly.Module(raw(code));
    const modes=[null,...[false,true].flatMap(fixed=>rules.map(rule=>createGuard(module,rule,fixed)))];
    const stream = new Blob([raw(vectors)]).stream().pipeThrough(new DecompressionStream('gzip'));
    const data = new Uint8Array(await new Response(stream).arrayBuffer());
    const events=['wait','unknown','spent','repeat','cycle','late'];
    let count=0,invalid=0;
    const same=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
    for (let i=12;i<data.length;i+=287) {
        const g=modes[data[i+253]], expected=data[i+254];
        const before=data.subarray(i,i+32), obs=data.subarray(i+32,i+252);
        const after=data.subarray(i+255,i+287);
        let actual=255;
        if (g) {
            let previous=g.snapshot();
            try {
                g.restore(before);
                previous=before;
                const step=g.step(obs,data[i+252]);
                actual=step.action+4*events.indexOf(step.reason);
                if(!same(g.snapshot(),after)||step.spent!==!!after[9]) throw Error('state '+count);
            } catch (err) {
                if (!(err instanceof RangeError) || !same(g.snapshot(),previous)) throw err;
            }
        }
        if(actual!==expected) throw Error('transition '+count);
        invalid+=Number(actual===255);
        count++;
    }
    return {count,invalid};
}"""


def test(shots=None):
    errors=[]
    def encoded(p):
        return b64encode(p.read_bytes()).decode("ascii")
    with sync_playwright() as engine:
        chrome=engine.chromium.launch(channel="chrome",headless=True)
        try:
            page=chrome.new_page(viewport=dict(width=960,height=446),offline=True)
            page.on("pageerror",lambda x:errors.append(str(x)))
            page.on("console",lambda x:errors.append(x.text) if x.type=="error" else None)
            page.goto(FIGURE.as_uri())
            rects=page.locator("text").evaluate_all("els=>els.map(x=>x.getBoundingClientRect().toJSON())")
            require(len(rects)==18,"chart labels")
            for i,a in enumerate(rects):
                require(0<=a["left"]<a["right"]<=960 and 0<=a["top"]<a["bottom"]<=446,"off chart")
                for b in rects[:i]:
                    require(min(a["right"],b["right"])<=max(a["left"],b["left"]) or
                            min(a["bottom"],b["bottom"])<=max(a["top"],b["top"]),"overlap")
            if shots:
                page.screenshot(path=shots)
            page.goto("about:blank")
            data=page.evaluate(CHECK,dict(source=WRAPPER.read_text("utf-8"),code=encoded(MODULE),
                                          vectors=encoded(CASES)))
            expected=read(REPORT/"conformance-smoke.json")["vectors"]
            require(data==dict(count=expected["records"],invalid=expected["invalid"]),"vector coverage")
            require(not errors,str(errors))
            return dict(browser=chrome.version,offline=True,errors=errors,**data,chart_labels=len(rects),
                        files={p.name:sha(p) for p in (FIGURE,MODULE,CASES,WRAPPER)})
        finally:
            chrome.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path)
    parser.add_argument("--screenshot",type=Path)
    args=parser.parse_args()
    result=test(args.screenshot)
    if args.out:
        save(args.out,result)
    print(result)
