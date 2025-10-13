#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy

def gen_space():
    xs = []
    for i in range(0, 128):
        x = [0 for ii in range(0, 128)]
        x[i] = 1
        xs.append(copy.deepcopy(x))
    return xs

def get_search_space():
    search_space = []
    bsp = gen_space()
    esp = gen_space()

    bmask = [1 for i in range(0, 128)]
    emask = [1 for i in range(0, 128)]
    
    for b in bsp:
        for e in esp:
            search_space.append(copy.deepcopy([b, e, bmask, emask]))
    return search_space
