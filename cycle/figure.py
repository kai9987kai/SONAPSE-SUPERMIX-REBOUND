"""Draw the finite timing limit from the locked scores and four-exit records."""
from xml.sax.saxutils import escape

from bench.files import read, save
from bench.independent import require
from .common import LOCKED, REPORT

PANEL={"confirm":"Confirmation","repeat":"Internal repeat"}


def limits(name):
    score=read(REPORT/f"{name}.json")
    choices=read(REPORT/f"{name}-directions.json")
    require(choices["seal"]==score["seal"],"different direction run")
    gate=score["gates"]["timing"]
    pair=score["contrasts"]["structured"]["CX-C2"]
    reach=score["reach"]["structured"]["C"]
    options=choices["counts"]["structured"]["CX"]
    n=pair["n"]
    actual=pair["rescues"]-pair["losses"]
    best=options["additional_over_prior"]
    eligible=reach["ceiling_wins"]
    target=reach["required_timing_wins"]
    require(gate["min_point"]==1 and n==8192 and target==82 and
            pair["losses"]==options["prior"]==0 and
            actual==options["actual"] and eligible==options["first"] and
            0<=actual<=best<=eligible<=target,"figure is specific to this study")
    return actual,best,eligible,target


def draw(data):
    require(tuple(data)==LOCKED,"panel order")
    ink="#0f3242"
    muted="#425d69"
    sea="#007c73"
    gold="#ae600b"
    slate="#546b82"
    pale="#dae5ea"
    labels=("Rescued by left turn","Other exit could win","All exits failed","Outside reach")
    descriptions=[]
    for name,(actual,best,eligible,target) in data.items():
        require(0<=actual<=best<=eligible<=target==82,"inconsistent bound")
        descriptions.append(f"{PANEL[name]} rescued {actual}. With hindsight {best} of the "
                            f"{eligible} eligible misses could be saved. The target was {target}.")
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 380" width="900" height="380" '
         'role="img" aria-labelledby="title desc">',
         '<title id="title">The alternating rule reached too few failures</title>',
         '<desc id="desc">'+escape(" ".join(descriptions))+'</desc>',
         '<rect width="900" height="380" rx="18" fill="#f7fafb"/>',
         '<g font-family="Segoe UI, Arial, sans-serif">']
    def text(x,y,body,size=16,color=ink,weight=400,anchor="start"):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}">{escape(body)}</text>')
    def mark(x,y,w,h,color):
        svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{color}"/>')
    text(40,43,"The new trigger reached too few failures",26,ink,700)
    text(40,73,"Each mark is one of the 82 extra wins required on 8,192 primary missions.",17,muted)
    for x,label,color in zip((40,269,501,695),labels,(sea,gold,slate,pale),strict=True):
        mark(x,99,12,16,color)
        text(x+20,113,label,15,ink,600)
    for y,(name,(actual,best,eligible,target)) in zip((156,262),data.items(),strict=True):
        text(40,y,PANEL[name],19,ink,700)
        text(858,y,f"{eligible} of {target} within reach",17,muted,600,"end")
        for i in range(target):
            color=sea if i<actual else gold if i<best else slate if i<eligible else pale
            mark(40+10*i,y+13,8,28,color)
        text(40,y+65,f"{actual} rescued",16,sea,700)
        text(208,y+65,f"{best-actual} more possible with hindsight",16,muted)
        text(510,y+65,f"{eligible-best} failed with every exit",16,muted)
    text(40,361,"Each replay tried one of four commands, then let the original receiver continue.",15,muted)
    svg.extend(["</g>","</svg>"])
    return ("\n".join(svg)+"\n").encode("utf-8")


def render(out):
    save(out/"timing-limit.svg",draw({name:limits(name) for name in LOCKED}))
