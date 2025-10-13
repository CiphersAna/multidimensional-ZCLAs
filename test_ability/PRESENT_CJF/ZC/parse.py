#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy

def trans2num(l):
    ll = []
    for n in l:
        ll.append(int(n))
    return ll

def parse():
    f = open("ine.txt")
    ines = f.readlines()
    f.close

    coes = []
    for ine in ines:
        b, e = ine.split("x")
        b = b.replace("An inequality (", "")
        b = b.replace(") ", "")
        coe = trans2num(b.split(","))
        e = e.replace(" + ", "")
        e = e.replace(" >= 0\n", "")
        coe.append(int(e))
        coes.append(copy.deepcopy(coe))
    return coes

def maskx(m, x):
    ret = 0
    for i in range(0, 4):
        ret = ret ^ (((m >> i) & 0x1) & ((x >> i) & 0x1))
    return ret

def gen_imp():
    sbox = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]
    lat = [[-8 for jj in range(0, 16)] for ii in range(0, 16)]
    for alpha in range(0, 16):
        for beta in range(0, 16):
            for x in range(0, 16):
                if maskx(alpha, x) == maskx(beta, sbox[x]):
                    lat[alpha][beta] += 1
    pp = []
    for a in range(0, 16):
        for b in range(0, 16):
            if lat[a][b] == 0:
                pp.append(copy.deepcopy([(a >> 0) & 0x1, (a >> 1) & 0x1, (a >> 2) & 0x1, (a >> 3) & 0x1] + [(b >> 0) & 0x1, (b >> 1) & 0x1, (b >> 2) & 0x1, (b >> 3) & 0x1]))

    return pp

def greedy():
    coes = parse()
    imps = gen_imp()

    mcoes = []

    while len(imps) > 0:
        max_count = 0
        max_coe = []
        for coe in coes:
            count = 0
            for p in imps:
                eva = 0
                for i in range(0, 8):
                    eva += (coe[i] * p[i])
                eva += coe[8]
                if eva < 0:
                    count += 1
            if count > max_count:
                max_count = count
                max_coe = copy.deepcopy(coe)

        mcoes.append(copy.deepcopy(max_coe))

        ncoes = []
        for coe in coes:
            if coe != max_coe:
                ncoes.append(coe)
        coes = copy.deepcopy(ncoes)

        nimps = []
        coe = max_coe
        for p in imps:
            eva = 0
            for i in range(0, 8):
                eva += (coe[i] * p[i])
            eva += coe[8]
            if eva >= 0:
                nimps.append(copy.deepcopy(p))
        imps = copy.deepcopy(nimps)

    for coe in mcoes:
        print(str(coe) + ",")

    return mcoes

def verify():
    coes = greedy()

    sbox = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]
    lat = [[-8 for jj in range(0, 16)] for ii in range(0, 16)]
    for alpha in range(0, 16):
        for beta in range(0, 16):
            for x in range(0, 16):
                if maskx(alpha, x) == maskx(beta, sbox[x]):
                    lat[alpha][beta] += 1
    ps = []
    ips = []
    for a in range(0, 16):
        for b in range(0, 16):
            if lat[a][b] == 0:
                ips.append(copy.deepcopy([(a >> 0) & 0x1, (a >> 1) & 0x1, (a >> 2) & 0x1, (a >> 3) & 0x1] + [(b >> 0) & 0x1, (b >> 1) & 0x1, (b >> 2) & 0x1, (b >> 3) & 0x1]))
            else:
                ps.append(copy.deepcopy([(a >> 0) & 0x1, (a >> 1) & 0x1, (a >> 2) & 0x1, (a >> 3) & 0x1] + [(b >> 0) & 0x1, (b >> 1) & 0x1, (b >> 2) & 0x1, (b >> 3) & 0x1]))

    for p in ips:
        flag = False
        for coe in coes:
            eva = 0
            for i in range(0, 8):
                eva += (coe[i] * p[i])
            eva += coe[8]
            if eva < 0:
                flag = True
                break
        if not flag:
            assert(False)

    for p in ps:
        flag = False
        for coe in coes:
            eva = 0
            for i in range(0, 8):
                eva += (coe[i] * p[i])
            eva += coe[8]
            if eva < 0:
                flag = True
                break
        if flag:
            assert(False)

if __name__ == "__main__":
    greedy()
    verify()
