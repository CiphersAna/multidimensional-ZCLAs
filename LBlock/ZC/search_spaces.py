#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy

def gen_bspace():
    xs = []
    for i in range(0, 8):
        x = [0 for ii in range(0, 64)]
        x[4 * i + 0] = 1
        x[4 * i + 1] = 1
        x[4 * i + 2] = 1
        x[4 * i + 3] = 1
        xs.append(copy.deepcopy(x))
    return xs

def gen_espace():
    xs = []
    for i in range(8, 16):
        x = [0 for ii in range(0, 64)]
        x[4 * i + 0] = 1
        x[4 * i + 1] = 1
        x[4 * i + 2] = 1
        x[4 * i + 3] = 1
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
