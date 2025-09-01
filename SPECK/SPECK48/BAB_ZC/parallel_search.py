#!/usr/bin/python
# -*- coding: UTF-8 -*-

import os
import copy
import time
import config_search
from multiprocessing import Process, Manager

import build_model

def determine_Ds(r_begin, r_end, b, e, bmask, emask, solve_file, thread_num):
    build_model.build_model2file(r_begin, r_end, b, e, bmask, emask, solve_file)
    return build_model.call_solver(thread_num, solve_file, r_begin, r_end)

def detect_AVP(r_begin, r_end, b, e, AVP, solve_file, thread_num):
    unnecessary_patterns = []
    solve_file = solve_file
    bmask = [1 for jj in range(0, config_search.bs)]
    emask = [1 for jj in range(0, config_search.bs)]

    for j in AVP[0]:
        bmask[j] = 0
    for j in AVP[1]:
        emask[j] = 0

    return determine_Ds(r_begin, r_end, b, e, bmask, emask, solve_file, thread_num)

def get_wight(x, l):
    y = 0
    for i in range(0, l):
        y += ((x >> i) & 0x1)
    return y

def get_pattern(order1_ups, x, l):
    pattern = [[], []]
    for i in range(0, l):
        if (((x >> i) & 0x1) == 1):
            pattern[0] = pattern[0] + order1_ups[i][0]
            pattern[1] = pattern[1] + order1_ups[i][1]
    return pattern

def is_zero(v):
    for i in range(0, len(v)):
        if v[i] == 1:
            return False
    return True

def re_re(l):
    ll = []
    for x in l:
        if x not in ll:
            ll.append(x)
    return ll

def get_size(AVP, b, e):
    bb = copy.deepcopy(b)
    for i in AVP[0]:
        bb[i] = 0 
    ee = copy.deepcopy(e)
    for i in AVP[1]:
        ee[i] = 0

    size = 0
    if is_zero(bb) and (len(re_re(copy.deepcopy(AVP[0]))) > 1):
        size += len(re_re(copy.deepcopy(AVP[0])))
    if is_zero(ee) and (len(re_re(copy.deepcopy(AVP[1]))) > 1):
        size += len(re_re(copy.deepcopy(AVP[1])))

    return size

def sort_AVP(AVP):
    mv = -1
    for l in AVP[0]:
        if l > mv:
            mv = l
    for l in AVP[1]:
        if l > mv:
            mv = l
    mv = mv + 1
    AVP0 = []
    for i in range(0, mv):
        if (i in AVP[0]) and (i not in AVP0):
            AVP0.append(i)
    AVP1 = []
    for i in range(0, mv):
        if (i in AVP[1]) and (i not in AVP1):
            AVP1.append(i)
    return copy.deepcopy([AVP0, AVP1])

def bab(r_begin, r_end, b, e, basic_AVPs, solve_file, thread_num):
    l = len(basic_AVPs)

    sl = [1 for ii in range(0, int(pow(2, l)))]

    for i in range(0, int(pow(2, l))):
        if (sl[i] == 0) or (get_wight(i, l) == 1):
            continue

        AVP = get_pattern(basic_AVPs, i, l)
        t1 = time.time()
        flag = detect_AVP(r_begin, r_end, b, e, AVP, solve_file, thread_num)
        t2 = time.time()
        print(int(pow(2, l)), i, flag, t2 - t1)
        if not flag:
            for j in range(i, int(pow(2, l))):
                if ((j & i) == i):
                    sl[j] = 0

    max_size = 0
    for i in range(0, int(pow(2, l))):
        if (sl[i] == 1):
            AVP = get_pattern(basic_AVPs, i, l)
            size = get_size(AVP, copy.deepcopy(b), copy.deepcopy(e))
            if size > max_size:
                max_size = size

    max_AVPs = []
    for i in range(0, int(pow(2, l))):
        if (sl[i] == 1):
            AVP = get_pattern(basic_AVPs, i, l)
            size = get_size(AVP, copy.deepcopy(b), copy.deepcopy(e))
            if size == max_size:
                max_AVPs.append(sort_AVP(copy.deepcopy(AVP)))

    return max_AVPs, max_size

def __search_Ds_process(share_dict, search_space, search_round, process_index, thread_num, cipher_name):

    dir0 = "Results"
    dir1 = "Results/{}_{}_{}".format(cipher_name, config_search.aim, search_round)
    dir2 = dir1 + "/process{}".format(process_index)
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

    f = open(result_file, "w")

    at1 = time.time()
    for each_search in search_space:
        search_count += 1
        b = each_search[0]
        e = each_search[1]
        basic_AVPs = each_search[2]

        t1 = time.time()
        AVPs, size = bab(0, 0 + search_round, b, e, basic_AVPs, solve_file, thread_num)
        t2 = time.time()
        distinguisher_count += 1
        f.write("Cost time {}, find AVP size of {}\n".format(t2 - t1, size))
        for AVP in AVPs:
            f.write(str(b) + "\n")
            f.write(str(e) + "\n")
            f.write(str(AVP) + "\n\n")

        f.write("=====================\n\n")
    at2 = time.time()
    f.write("Cost {}, finish search".format(at2 - at1))
    f.close()
    share_dict[str(process_index)] = [distinguisher_count, at2 - at1]

def search_Ds_process(search_round, search_space, cipher_name, process_num, thread_num):
    partion = len(search_space) // process_num
    tt1 = time.time()
    with Manager() as manager:
        shared_dict = manager.dict()
        processes = []
        for i in range(0, process_num):
            search_space_process = copy.deepcopy(search_space[partion * i : partion * (i + 1)])
            p = Process(target=__search_Ds_process, args=(shared_dict, search_space_process, search_round, i, thread_num, cipher_name))
            p.start()
            processes.append(p)

        for p in processes:
            p.join()
        tt2 = time.time()
        total_distinguisher_num = 0
        total_times = 0
        for i in range(0, process_num):
            total_distinguisher_num += shared_dict[str(i)][0]
            total_times += shared_dict[str(i)][1]
        result = "Results/{}_{}_{}/result.txt".format(cipher_name, config_search.aim, search_round)
        f = open(result, "w")
        f.write("Cost {} (total {}), finish search\n".format(tt2 - tt1, total_times, total_distinguisher_num, search_round))
        f.close()
