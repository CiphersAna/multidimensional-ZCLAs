#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy
import config_search

def gen_bspace():
    bs = config_search.bs
    xs = []
    for i in range(0, 16):
        x = [0 for ii in range(0, bs)]
        x[i] = 1
        xs.append(copy.deepcopy(x))
    return xs

def gen_espace():
    bs = config_search.bs
    xs = []
    for i in range(16, 32):
        x = [0 for ii in range(0, bs)]
        x[i] = 1
        xs.append(copy.deepcopy(x))
    return xs

def get_search_space():
    search_space = []
    bs = config_search.bs
    bsp = gen_bspace()
    esp = gen_espace()

    bmask = [1 for i in range(0, bs)]
    emask = [1 for i in range(0, bs)]
    
    for b in bsp:
        for e in esp:
            search_space.append(copy.deepcopy([b, e, bmask, emask]))
    return search_space
