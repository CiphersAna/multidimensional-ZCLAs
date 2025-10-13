#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy

def maskx(m, x):
    ret = 0
    for i in range(0, 4):
        ret = ret ^ (((m >> i) & 0x1) & ((x >> i) & 0x1))
    return ret

def gen_lat():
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
            if lat[a][b] != 0:
                pp.append(copy.deepcopy([(a >> 0) & 0x1, (a >> 1) & 0x1, (a >> 2) & 0x1, (a >> 3) & 0x1] + [(b >> 0) & 0x1, (b >> 1) & 0x1, (b >> 2) & 0x1, (b >> 3) & 0x1]))

    for p in pp:
        print(str(p) + ",\\")


if __name__ == "__main__":
    gen_lat()
