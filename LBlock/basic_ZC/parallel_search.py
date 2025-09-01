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

def detect_basic_AVP_process(share_dict, process_index, r_begin, r_end, b, e, possible_AVPs, solve_file, thread_num):
    basic_AVP = []
    solve_file = solve_file[0:-3] + "_p{}.stp".format(process_index)
    for i in range(0, len(possible_AVPs)):
        bmask = [1 for jj in range(0, config_search.bs)]
        emask = [1 for jj in range(0, config_search.bs)]

        possible_AVP = possible_AVPs[i]
        for j in possible_AVP[0]:
            bmask[j] = 0
        for j in possible_AVP[1]:
            emask[j] = 0

        t1 = time.time()
        flag = determine_Ds(r_begin, r_end, b, e, bmask, emask, solve_file, thread_num)
        t2 = time.time()
        print(i, flag, t2 - t1)
        if flag:
            basic_AVP.append(copy.deepcopy(possible_AVP))
    share_dict[str(process_index)] = basic_AVP

def detect_basic_AVP(r_begin, r_end, b, e, solve_file, thread_num):
    search_space = []

    bap = []
    for i in range(0, len(b)):
        if b[i] == 1:
            bap.append(copy.deepcopy(i))
    eap = []
    for i in range(0, len(e)):
        if e[i] == 1:
            eap.append(copy.deepcopy(i))

    for i in range(0, config_search.ws // 4):
        search_space.append(copy.deepcopy([[4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3] + copy.deepcopy(bap), []]))
    for i in range(config_search.ws // 4, config_search.bs // 4):
        search_space.append(copy.deepcopy([[], [4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3] + copy.deepcopy(eap)]))

    basic_AVP = []

    process_num = config_search.sub_process_num
    partion = len(search_space) // process_num
    tt1 = time.time()
    with Manager() as manager:
        shared_dict = manager.dict()
        processes = []
        for i in range(0, process_num):
            search_space_process = copy.deepcopy(search_space[partion * i : partion * (i + 1)])
            p = Process(target=detect_basic_AVP_process, args=(shared_dict, i, r_begin, r_end, b, e, search_space_process, solve_file, thread_num))
            p.start()
            processes.append(p)

        for p in processes:
            p.join()
        tt2 = time.time()
        total_distinguisher_num = 0
        total_times = 0
        for i in range(0, process_num):
            basic_AVP += shared_dict[str(i)]
    return basic_AVP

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
    basic_AVP_process = []
    at1 = time.time()
    for each_search in search_space:
        search_count += 1
        b = each_search[0]
        e = each_search[1]

        t1 = time.time()
        basic_AVP = detect_basic_AVP(0, 0 + search_round, b, e, solve_file, thread_num)
        t2 = time.time()
        distinguisher_count += 1
        f.write("Cost time {}, find {} basic AVP\n".format(t2 - t1, len(basic_AVP)))
        f.write(str(b) + "\n")
        f.write(str(e) + "\n")
        f.write(str(basic_AVP) + "\n\n")

        f.write(str([b, e, basic_AVP]) + "\n")
        basic_AVP_process.append(copy.deepcopy([b, e, basic_AVP]))
        f.write("=====================\n\n")
    at2 = time.time()
    f.write("Cost {}, finish search of basic_AVP of {} {}-round distinguishers".format(at2 - at1, distinguisher_count, search_round))
    f.close()
    share_dict[str(process_index)] = [distinguisher_count, at2 - at1, basic_AVP_process]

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
        basic_AVP = []
        for i in range(0, process_num):
            total_distinguisher_num += shared_dict[str(i)][0]
            total_times += shared_dict[str(i)][1]
            basic_AVP += shared_dict[str(i)][2]
        result = "Results/{}_{}_{}/result.txt".format(cipher_name, config_search.aim, search_round)
        f = open(result, "w")
        f.write("Cost {} (total {}), finish search\n".format(tt2 - tt1, total_times, total_distinguisher_num, search_round))
        f.close()

        df = "Results/{}_{}_{}/basic_AVP.py".format(cipher_name, config_search.aim, search_round)
        f = open(df, "w")
        f.write(r"#!/usr/bin/python" + "\n" + "# -*- coding: UTF-8 -*-" + "\n")
        f.write("basic_AVP = [")
        for dd in basic_AVP:
            f.write(str(dd) + ",\n")
        f.write("]\n")
        f.close()
