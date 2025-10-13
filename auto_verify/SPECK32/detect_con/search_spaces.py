#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy

def get_search_space():
    search_space = []

    bv = [0 for ii in range(0, 32)]
    ev = [0 for ii in range(0, 32)]
    bv[5] = 1
    ev[3] = 1

    bsp = [bv]
    esp = [ev]

    bmask = [1 for i in range(0, 32)]
    emask = [1 for i in range(0, 32)]
    for j in [2, 3, 4, 5, 16, 17, 18, 19, 20, 21]:
        emask[j] = 0

    for b in bsp:
        for e in esp:
            search_space.append(copy.deepcopy([b, e, bmask, emask]))
    return search_space
