"""Design sensitivities before controller outcomes. No study observations read."""
from math import sqrt
from statistics import NormalDist
from bench.stats import endpoint
from bench.files import save
from .common import STUDY, SPECS, REPORT


def design():
    a=STUDY["analysis"]
    tail=a["alpha"]/(len(a["panels"])*len(a["tests"]))
    norm=NormalDist()
    z=norm.inv_cdf(1-tail)
    output={}
    for name in a["panels"]:
        spec=SPECS[name]
        devices=spec["structured"]
        m=spec["repeats"]
        values=[]
        for discordance in (.01,.03,.05):
            for rho in (0.,.10,.25):
                deff=1+(m-1)*rho
                se=sqrt(discordance*deff/(devices*m))
                values.append(dict(discordance=discordance,icc=rho,design_effect=deff,
                    se_pp=100*se,normal_80pct_sign_pp=100*se*(z+norm.inv_cdf(.8)),
                    normal_sign_power_if_one_pp=norm.cdf(.01/se-z)))
        output[name]=dict(devices=devices,layouts_per_device=m,assignments=devices*m,scenarios=values,
             all_tie_adjusted_harm_pp=100*endpoint(0.,devices//2,tail/4,True),
             all_tie_healthy_harm_pp=100*endpoint(0.,spec["healthy"],tail/2,True),
             zero_opportunities_upper_pp=100*endpoint(0.,devices,.025,True))
    return dict(scope="Normal planning approximation for a positive sign only. No gate-power claim.",
                lower_tail=tail,cutoff_z=z,panels=output)


if __name__=="__main__":
    result=design()
    save(REPORT/"precision.json",result)
    print(result["lower_tail"],result["panels"]["confirm"]["scenarios"][4])
