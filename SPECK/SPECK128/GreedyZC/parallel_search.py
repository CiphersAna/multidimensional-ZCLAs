#!/usr/bin/python
# -*- coding: UTF-8 -*-

import os
import copy
import time
import config_search
import random
from multiprocessing import Process, Manager

import build_model

def determine_Ds(r_begin, r_end, b, e, bmask, emask, solve_file, thread_num):
    build_model.build_model2file(r_begin, r_end, b, e, bmask, emask, solve_file)
    return build_model.call_solver(thread_num, solve_file, r_begin, r_end)

def detect_unnecessary_pattern(r_begin, r_end, b, e, pattern, solve_file, thread_num):
    unnecessary_patterns = []
    solve_file = solve_file
    bmask = [1 for jj in range(0, config_search.bs)]
    emask = [1 for jj in range(0, config_search.bs)]

    for j in pattern[0]:
        bmask[j] = 0
    for j in pattern[1]:
        emask[j] = 0

    return determine_Ds(r_begin, r_end, b, e, bmask, emask, solve_file, thread_num)

def re_re(l):
    ll = []
    for x in l:
        if x not in ll:
            ll.append(x)
    return ll

def __greedy_up(r_begin, r_end, b, e, order1_ups, solve_file, thread_num):
    ps = copy.deepcopy(order1_ups)
    pattern = [[], []]
    count = 0
    while True:
        i = random.randint(0, len(ps) - 1)

        pattern1 = copy.deepcopy(pattern)
        pattern1[0] += ps[i][0]
        pattern1[1] += ps[i][1]

        t1 = time.time()
        flag = detect_unnecessary_pattern(r_begin, r_end, b, e, pattern1, solve_file, thread_num)
        t2 = time.time()
        print(flag)
        if flag:
            count = 0
            pattern = copy.deepcopy(pattern1)
        else:
            count += 1

        ps.remove(ps[i])

        if (len(ps) == 0) or (count > config_search.max_greedy0):
            break

    return pattern

def greedy_up(r_begin, r_end, b, e, order1_ups, solve_file, thread_num):
    pattern = [[], []]
    for i in range(0, config_search.max_greedy1):
        pattern1 = __greedy_up(r_begin, r_end, b, e, order1_ups, solve_file, thread_num)
        if (len(pattern1[0]) + len(pattern1[1])) > (len(pattern[0]) + len(pattern[1])):
            pattern = copy.deepcopy(pattern1)
    return pattern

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
        order1_ups = each_search[2]

        t1 = time.time()
        up = greedy_up(0, 0 + search_round, b, e, order1_ups, solve_file, thread_num)
        t2 = time.time()
        distinguisher_count += 1
        f.write("Cost time {}, find unnecessary pattern size of {}\n".format(t2 - t1, len(re_re(up[0])) + len(re_re(up[1]))))
        f.write(str(b) + "\n")
        f.write(str(e) + "\n")
        f.write(str(re_re(up[0])) + "\n")
        f.write(str(re_re(up[1])) + "\n\n")

        f.write("=====================\n\n")
    at2 = time.time()
    f.write("Cost {}, finish search".format(at2 - at1))
    f.close()
    share_dict[str(process_index)] = [distinguisher_count, at2 - at1]

def division_space(search_space, process_num):
    p = [[] for ii in range(0, process_num)]
    for i in range(0, len(search_space)):
        p[i % process_num].append(copy.deepcopy(search_space[i]))
    return p

def search_Ds_process(search_round, search_space, cipher_name, process_num, thread_num):
    partion = division_space(search_space, process_num)
    tt1 = time.time()
    with Manager() as manager:
        shared_dict = manager.dict()
        processes = []
        for i in range(0, process_num):
            search_space_process = copy.deepcopy(partion[i])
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
