#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy
import detect_pos
import search_spaces

if __name__ == "__main__":
    search_round = 5
    search_space = search_spaces.get_search_space()
    cipher_name = "SPECK"
    process_num = 1
    thread_num = 1
    detect_pos.detect_pos(search_round, search_space, cipher_name, thread_num)
