"""Same denominators, actual net wins and a bounded hindsight comparison."""
from xml.sax.saxutils import escape
from bench.files import read, save
from bench.independent import require
from .common import LOCKED, REPORT

TITLES={"confirm":"Confirmation","repeat":"Internal repeat"}


def limits(panel):
    score=read(REPORT/f"{panel}.json")
    result=read(REPORT/f"{panel}-directions.json")
    require(score["seal"]==result["seal"],"unrelated directions")
    pair=score["contrasts"]["structured"]["CL-CX"]
    reach=score["reach"]["structured"]["C"]
    extra=result["counts"]["structured"]["CL"]
    net=pair["rescues"]-pair["losses"]
    best=extra["additional_over_prior"]
    misses=reach["ceiling_wins"]
    required=reach["required_timing_wins"]
    require(pair["n"]==8192 and score["gates"]["timing"]["min_point"]==1 and required==82 and
            extra["net_fixed"]==net and 0<=pair["rescues"]<=best<=misses<=extra["first"],"inconsistent chart")
    return dict(net=net,best=best,misses=misses,eligible=extra["first"],needed=required,
                rescued=pair["rescues"],lost=pair["losses"])


def draw(data):
    require(tuple(data)==LOCKED,"panel order")
    ink,muted,green,amber,rose="#102e40","#465e6c","#00766a","#9c5700","#ae4227"
    lo=min(-4,min(v["net"] for v in data.values())-2)
    high=max(82,max(v["best"] for v in data.values()))+5
    def x(n):
        return round(244+(n-lo)*592/(high-lo),1)
    description=" ".join(f"{TITLES[k]} had {v['rescued']} rescues, {v['lost']} lost wins and at most "
        f"{v['best']} extra wins with hindsight." for k,v in data.items())
    doc=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="446" viewBox="0 0 960 446" '
         'role="img" aria-labelledby="title description">',
         '<title id="title">One search turn after four pickups</title>',
         '<desc id="description">'+escape(description)+'</desc>',
         '<rect width="960" height="446" rx="18" fill="#f5f8f8"/>',
         '<g font-family="Segoe UI, Arial, sans-serif">']
    def label(a,b,text,size=16,color=ink,bold=400,anchor="start"):
        doc.append(f'<text x="{a}" y="{b}" fill="{color}" font-size="{size}" font-weight="{bold}" '
                   f'text-anchor="{anchor}">{escape(str(text))}</text>')
    def line(a,b,c,d,color,thick=1):
        doc.append(f'<path d="M{a} {b}L{c} {d}" stroke="{color}" stroke-width="{thick}" stroke-linecap="round"/>')
    label(30,40,"One search turn after four pickups",26,ink,700)
    label(30,68,"Extra wins over the earlier rules · 8,192 paired structured missions per panel",16,muted)
    label(x(0),103,"0",14,muted,600,"middle")
    label(x(82),103,"82 needed",14,ink,700,"middle")
    for n,(panel,v) in enumerate(data.items()):
        top=112+n*130
        doc.append(f'<rect x="20" y="{top}" width="920" height="122" rx="11" fill="white"/>')
        label(36,top+27,TITLES[panel],18,ink,700)
        label(248,top+27,f"{v['eligible']} late turns   ·   {v['misses']} earlier failures   ·   "
              f"{v['rescued']} rescued   ·   {v['lost']} wins lost",15,muted)
        for t in (0,82):
            line(x(t),top+40,x(t),top+108,"#94a8ae",1.5)
        for i,(title,value,color) in enumerate((("Observed net",v["net"],green if v["net"]>=0 else rose),
                                             ("Best with hindsight",v["best"],amber))):
            y=top+56+i*35
            label(36,y+6,title,16,muted,600)
            line(244,y,836,y,"#dce7e7",2)
            line(x(0),y,x(value),y,color,7)
            doc.append(f'<circle cx="{x(value)}" cy="{y}" r="6" fill="{color}"/>')
            label(909,y+6,f"{value:+d}" if value else "0",18,color,700,"end")
    label(30,400,"The hindsight bound lets a reviewer choose any of four commands or defer to the earlier rule.",16,muted)
    label(30,425,"It uses completed outcomes and applies only at the recorded late turns.",16,muted)
    return ("\n".join(doc)+"\n</g></svg>\n").encode("utf-8")


if __name__=="__main__":
    data={k:limits(k) for k in LOCKED}
    save(REPORT/"timing-limit.svg",draw(data))
    print(data)
