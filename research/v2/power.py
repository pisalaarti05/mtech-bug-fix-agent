"""Exact paired design sensitivity, conservative Holm first threshold."""
from math import comb


def mass(n, k, p):
    return comb(n, k) * p**k * (1-p)**(n-k)


def detectable(n, discordance):
    # Condition on the number of discordant pairs, then average over its distribution.
    terms = []
    for m in range(1, n+1):
        tail = 0
        for k in range((m+1)//2):
            tail += mass(m, k, .5)
            if 2*tail > .05/4:
                break
            terms.append((mass(n, m, discordance), m, k))
    def power(delta):
        p = .5 + delta/(2*discordance)
        return sum(w*(mass(m,k,p)+mass(m,m-k,p)) for w,m,k in terms)
    lo, hi = 0., discordance
    if power(hi) < .8:
        return "unattainable"
    for _ in range(35):
        mid = (lo+hi)/2
        if power(mid) >= .8:
            hi = mid
        else:
            lo = mid
    return f"{100*hi:.2f}"


if __name__ == "__main__":
    for n in (60,80,100):
        print(n, *(detectable(n,d) for d in (.1,.2,.3,.4)))
