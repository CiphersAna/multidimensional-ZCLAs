#!/usr/bin/python
# -*- coding: UTF-8 -*-

import os
import copy
import time
from multiprocessing import Process, Manager

import build_model

def determine_Ds(r_begin, r_end, b, e, bmask, emask, solve_file, thread_num, p):
    build_model.build_model2file(r_begin, r_end, b, e, bmask, emask, solve_file, p)
    return build_model.call_solver(thread_num, solve_file, r_begin, r_end)

def detect_pos(search_round, search_space, cipher_name, thread_num):

    dir0 = "Results"
    dir1 = "Results/{}_{}".format(cipher_name, search_round)
    dir2 = dir1 + "/process{}".format(0)
    if not os.path.exists(dir0):
        os.makedirs(dir0)
    if not os.path.exists(dir1):
        os.makedirs(dir1)
    if not os.path.exists(dir2):
        os.makedirs(dir2)

    solve_file = "{}/{}".format(dir2, "model_r{}.stp".format(search_round))
    result_file = "{}/{}".format(dir2, "model_r{}.txt".format(search_round))

    distinguisher_count = 0
    search_count = 0
    total_search_count = len(search_space)

    distinguisher = []
    f = open(result_file, "w")

    at1 = time.time()

    each_search = search_space[0]
    b = each_search[0]
    e = each_search[1]
    bmask = each_search[2]
    emask = each_search[3]
    p = []
    for i in range(0, 32):
        pp = copy.deepcopy(p)
        pp.append(i)
        flag = determine_Ds(0, 0 + search_round, b, e, bmask, emask, solve_file, thread_num, pp)
        if flag:
            p = copy.deepcopy(pp)
    np = []
    for i in range(0, 32):
        if i not in p:
            np.append(i)
    print(np)
