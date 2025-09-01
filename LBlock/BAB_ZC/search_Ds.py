#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy
import config_search
import parallel_search
import search_spaces

if __name__ == "__main__":
    search_round = 13
    search_space = search_spaces.get_search_space()
    cipher_name = config_search.name
    process_num = 28
    thread_num = 1
    parallel_search.search_Ds_process(search_round, search_space, cipher_name, process_num, thread_num)
