#!/usr/bin/python
# -*- coding: UTF-8 -*-

import os
import copy
import time
from multiprocessing import Process, Manager

import build_model

def determine_Ds(r_begin, r_end, b, e, bmask, emask, solve_file, thread_num):
    build_model.build_model2file(r_begin, r_end, b, e, bmask, emask, solve_file)
    return build_model.call_solver(thread_num, solve_file, r_begin, r_end)

def __search_Ds_process(share_dict, search_space, search_round, process_index, thread_num, cipher_name):

    dir0 = "Results"
    dir1 = "Results/{}_{}".format(cipher_name, search_round)
    dir2 = dir1 + "/process{}".format(process_index)
    if not os.path.exists(dir0):
        os.makedirs(dir0)
    if not os.path.exists(dir1):
        os.makedirs(dir1)
    if not os.path.exists(dir2):
        os.makedirs(dir2)

    solve_file = "{}/{}".format(dir2, "model_r{}.lp".format(search_round))
    result_file = "{}/{}".format(dir2, "model_r{}.txt".format(search_round))

    distinguisher_count = 0
    search_count = 0
    total_search_count = len(search_space)

    distinguisher = []
    f = open(result_file, "w")

    at1 = time.time()
    for each_search in search_space[0 : 1]:
        search_count += 1
        b = each_search[0]
        e = each_search[1]
        bmask = each_search[2]
        emask = each_search[3]

        t1 = time.time()
        flag = determine_Ds(0, 0 + search_round, b, e, bmask, emask, solve_file, thread_num)
        t2 = time.time()
        print(search_count, total_search_count, flag, each_search, t2 - t1)
        if flag:
            distinguisher_count += 1
            distinguisher.append(copy.deepcopy(each_search))
            f.write("Cost time {}, distinguisher count {}\n".format(t2 - t1, distinguisher_count))
            f.write(str(each_search) + "\n\n\n")
    at2 = time.time()
    f.write("Cost {}, we find {} {}-round distinguishers".format(at2 - at1, distinguisher_count, search_round))
    f.close()
    share_dict[str(process_index)] = [distinguisher_count, at2 - at1, distinguisher]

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
        distinguisher = []
        for i in range(0, process_num):
            total_distinguisher_num += shared_dict[str(i)][0]
            total_times += shared_dict[str(i)][1]
            distinguisher += shared_dict[str(i)][2]
        result = "Results/{}_{}/result.txt".format(cipher_name, search_round)
        f = open(result, "w")
        f.write("Cost {} (total {}), find {} {}-round Ds\n".format(tt2 - tt1, total_times, total_distinguisher_num, search_round))
        f.close()

        df = "Results/{}_{}/distinguisher.py".format(cipher_name, search_round)
        f = open(df, "w")
        f.write(r"#!/usr/bin/python" + "\n" + "# -*- coding: UTF-8 -*-" + "\n")
        f.write("ZC = [")
        for dd in distinguisher:
            f.write(str(dd) + ",\n")
        f.write("]\n")
        f.close()
