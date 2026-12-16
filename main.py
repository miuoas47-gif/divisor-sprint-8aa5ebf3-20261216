# Sum of divisors sigma(X) for up to 128 integers X < 2^62.
# Method: trial division by primes to 97, deterministic Miller-Rabin
# (Sinclair base set, valid below 2^64), square/cube shortcuts, a short
# Fermat search for close factors, then Pollard-Brent with batched gcd.
# Fully deterministic: fixed bases, fixed rho polynomials, no randomness.
from os import listdir
from math import gcd, isqrt, cbrt

SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53,
         59, 61, 67, 71, 73, 79, 83, 89, 97)


def is_prime(n):
    # n > 97 and coprime to all primes <= 97.
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 1373653:
        bases = (2, 3)
    elif n < 25326001:
        bases = (2, 3, 5)
    elif n < 3215031751:
        bases = (2, 3, 5, 7)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    # Short Fermat search: catches semiprimes with close factors at once.
    a = isqrt(n)
    for _ in range(160):
        a += 1
        b2 = a * a - n
        b = isqrt(b2)
        if b * b == b2:
            return a - b
    # Pollard-Brent, retrying with the next polynomial if a run collapses.
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        ys = y
        x = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = r - k
                if lim > 64:
                    lim = 64
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 64
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 2


def sigma_large(n):
    # n > 97*97, no prime factor <= 97. Factor it and multiply sigma parts.
    factors = {}
    stack = [n]
    while stack:
        m = stack.pop()
        if m <= 9409:  # composite would need a factor <= 97: impossible
            factors[m] = factors.get(m, 0) + 1
            continue
        r = isqrt(m)
        if r * r == m:
            stack.append(r)
            stack.append(r)
            continue
        t = round(cbrt(m))
        if t * t * t == m:
            stack.extend((t, t, t))
            continue
        if is_prime(m):
            factors[m] = factors.get(m, 0) + 1
            continue
        d = pollard(m)
        stack.append(d)
        stack.append(m // d)
    result = 1
    for p, e in factors.items():
        term = 1
        power = 1
        for _ in range(e):
            power *= p
            term += power
        result *= term
    return result


def sigma(x):
    n = x
    result = 1
    for p in SMALL:
        if p * p > n:
            break
        if n % p == 0:
            term = 1
            power = 1
            while n % p == 0:
                n //= p
                power *= p
                term += power
            result *= term
            if n == 1:
                return result
    if n == 1:
        return result
    if n <= 9409:
        return result * (n + 1)
    return result * sigma_large(n)


name = listdir("/input")[0]
with open("/input/" + name, "rb") as f:
    data = f.read().split()
count = int(data[0])
cache = {}
out = []
for token in data[1:1 + count]:
    x = int(token)
    v = cache.get(x)
    if v is None:
        v = sigma(x)
        cache[x] = v
    out.append(str(v))
with open("/output/" + name[:-3] + ".out", "w") as f:
    f.write("\n".join(out))
    f.write("\n")
