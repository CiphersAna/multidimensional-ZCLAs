#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy

def gen_bspace():
    xs = []
    for i in range(0, 16):
        for v in range(1, 16):
            x = [0 for ii in range(0, 64)]
            for j in range(0, 4):
                x[4 * i + j] = (v >> j) & 0x1
            xs.append(copy.deepcopy(x))
    return xs

def gen_espace():
    xs = []
    for i in range(0, 16):
        for v in range(1, 16):
            x = [0 for ii in range(0, 64)]
            for j in range(0, 4):
                x[4 * i + j] = (v >> j) & 0x1
            xs.append(copy.deepcopy(x))
    return xs

def get_search_space():
    search_space = []
    bsp = gen_bspace()
    esp = gen_espace()

    bmask = [1 for i in range(0, 64)]
    emask = [1 for i in range(0, 64)]
    
    for b in bsp:
        for e in esp:
            search_space.append(copy.deepcopy([b, e, bmask, emask]))
    return search_space
