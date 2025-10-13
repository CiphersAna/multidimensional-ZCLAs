#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy
import detect_con
import search_spaces

if __name__ == "__main__":
    search_round = 6
    search_space = search_spaces.get_search_space()
    cipher_name = "PRESENT"
    process_num = 1
    thread_num = 1
    detect_con.detect_con(search_round, search_space, cipher_name, thread_num)
