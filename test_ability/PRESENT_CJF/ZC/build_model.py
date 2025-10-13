#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy
import subprocess
from gurobipy import *

ine = [[-1, 3, 3, 3, -1, -1, 4, -1, 0],
[1, -1, -2, 1, 1, 2, 2, 2, 0],
[-1, 4, 4, 3, 4, -1, -1, -1, 0],
[0, -1, -1, 0, -1, -1, 0, -1, 4],
[3, -1, 1, -1, -1, 2, 3, 2, 0],
[1, 0, 0, 0, 1, -1, 1, -1, 1],
[0, -1, -1, 1, -1, 0, -1, 0, 3],
[2, 1, 2, 2, 0, -1, -1, 1, 0],
[-1, -1, -1, -1, 4, 4, 3, 4, 0],
[-2, 1, -1, -1, -1, -1, 2, -1, 5],
[-2, -1, 1, -1, -1, -1, 2, -1, 5],
[0, 1, 1, -1, 0, 1, -1, 1, 1],
[-1, 0, -1, 1, 0, -1, -1, 1, 3],
[1, 1, 1, 2, 1, 1, -1, -1, 0],
[-1, -1, -1, 2, -1, 1, -2, -1, 5],
[0, -1, -1, 1, 1, 0, 1, 0, 1],
[0, -1, -1, -1, 0, -1, -1, -1, 5],
[-1, 0, 0, 1, 0, 1, 1, 1, 0],
[2, 1, -1, -1, 0, 1, 2, 2, 0],
[-1, 1, 1, -1, -2, -2, 1, -2, 6],
[-1, -1, -1, -1, 0, 1, -1, 1, 4],
[0, -1, 0, 1, -1, -1, -1, 1, 3],
[-1, 1, -1, -1, 0, 0, 1, -1, 3],
[2, -1, 1, -1, 0, 2, 2, 1, 0],
[3, 1, -1, -1, -1, 2, 3, 2, 0],
[1, 1, 0, 1, 0, 1, -1, -1, 1],
[1, -1, -1, 0, 0, -1, 0, -1, 3],
[-1, -1, 1, -1, 1, 0, 1, 1, 2],
[0, 1, 2, 2, 2, 1, -1, -1, 0],
[1, 1, 1, 2, 1, -1, -1, 1, 0],
[-1, 3, 3, 3, -1, -1, 4, -1, 0],
[1, -1, -2, 1, 1, 2, 2, 2, 0],
[-1, 4, 4, 3, 4, -1, -1, -1, 0],
[0, -1, -1, 0, -1, -1, 0, -1, 4],
[3, -1, 1, -1, -1, 2, 3, 2, 0],
[1, 0, 0, 0, 1, -1, 1, -1, 1],
[0, -1, -1, 1, -1, 0, -1, 0, 3],
[2, 1, 2, 2, 0, -1, -1, 1, 0],
[-1, -1, -1, -1, 4, 4, 3, 4, 0],
[-2, 1, -1, -1, -1, -1, 2, -1, 5],
[-2, -1, 1, -1, -1, -1, 2, -1, 5],
[0, 1, 1, -1, 0, 1, -1, 1, 1],
[-1, 0, -1, 1, 0, -1, -1, 1, 3],
[1, 1, 1, 2, 1, 1, -1, -1, 0],
[-1, -1, -1, 2, -1, 1, -2, -1, 5],
[0, -1, -1, 1, 1, 0, 1, 0, 1],
[0, -1, -1, -1, 0, -1, -1, -1, 5],
[-1, 0, 0, 1, 0, 1, 1, 1, 0],
[2, 1, -1, -1, 0, 1, 2, 2, 0],
[-1, 1, 1, -1, -2, -2, 1, -2, 6],
[-1, -1, -1, -1, 0, 1, -1, 1, 4],
[0, -1, 0, 1, -1, -1, -1, 1, 3],
[-1, 1, -1, -1, 0, 0, 1, -1, 3],
[2, -1, 1, -1, 0, 2, 2, 1, 0],
[3, 1, -1, -1, -1, 2, 3, 2, 0],
[1, 1, 0, 1, 0, 1, -1, -1, 1],
[1, -1, -1, 0, 0, -1, 0, -1, 3],
[-1, -1, 1, -1, 1, 0, 1, 1, 2],
[0, 1, 2, 2, 2, 1, -1, -1, 0],
[1, 1, 1, 2, 1, -1, -1, 1, 0]]


def sbox_single(x, y):
    statement = []
    for row in ine:
        v = x + y
        tmp = []
        for i in range(0, 8):
            tmp.append(str(row[i]) + " " + v[i])
        tmp1 = " + ".join(tmp)
        tmp1 = tmp1.replace("+ -", "- ")
        s = str(-row[8])
        s = s.replace("--", "")
        tmp1 += " >= " + s
        statement.append(tmp1)

    return statement

def sbox_layer(x, y):
    statement = []
    for i in range(0, 16):
        statement += sbox_single(x[4 * i : (4 * i + 4)], y[4 * i : (4 * i + 4)])
    return statement

def pbox_layer(x):
    perm = [0, 16, 32, 48, 1, 17, 33, 49, 2, 18, 34, 50, 3, 19, 35, 51, \
        4, 20, 36, 52, 5, 21, 37, 53, 6, 22, 38, 54, 7, 23, 39, 55, \
        8, 24, 40, 56, 9, 25, 41, 57, 10, 26, 42, 58, 11, 27, 43, 59, \
        12, 28, 44, 60, 13, 29, 45, 61, 14, 30, 46, 62, 15, 31, 47, 63]
    y = ["" for i in range(0, 64)]
    for i in range(0, 64):
        y[i] = x[perm[i]]
    return y

def var_declare(var_name, r, var_len):
    return ["{}_{}_{}".format(var_name, r, i) for i in range(0, var_len)]

def header():
    return "Minimize\n\nSubject To\n"

def trailer(all_var):
    statement = "Binary\n"
    for var in all_var:
        for l in range(0, len(var)):
            statement += "{}\n".format(var[l])
    statement += "END"
    return statement

def set_mask(x, alpha):
    statement = []
    for i in range(0, len(x)):
        statement.append("{} = {}".format(x[i], alpha[i]))
    return statement

def set_value(d, b, bmask):
    di = d
    statement = []
    for j in range(0, len(di)):
        if bmask[j] == 1:
            statement.append("{} = {}".format(di[j], b[j]))
    orv = 0
    for j in range(0, len(di)):
        if bmask[j] == 1:
            orv = orv | (b[j])
    var = []
    for j in range(0, len(di)):
        if bmask[j] == 0:
            var.append(di[j])
    var.append("{}".format(orv))
    if len(var) > 1:
        statement.append("({}) = 1".format(" | ".join(var)))
    return statement

def body(r_begin, r_end, bv, ev, bmask, emask):
    statement = []
    all_var = []

    b_var = []
    e_var = []

    x = var_declare("x", r_begin, 64)
    all_var.append(copy.deepcopy(x))
    b_var = copy.deepcopy(x)

    for r in range(r_begin, r_end):

        x1 = var_declare("x", r + 1, 64)
        all_var.append(copy.deepcopy(x1))

        if r == (r_end - 1):
            px1 = x1
        else:
            px1 = pbox_layer(x1)
        statement += sbox_layer(x, px1)

        x = copy.deepcopy(x1)

    e_var = copy.deepcopy(x)

    statement += set_value(b_var, bv, bmask)
    statement += set_value(e_var, ev, emask)

    return statement, all_var

def build_model(r_begin, r_end, b, e, bmask, emask):
    statement = ""

    bst, all_var = body(r_begin, r_end, b, e, bmask, emask)

    statement += header()
    for st in bst:
        statement += "{}\n".format(st)
    statement += trailer(all_var)
    return statement

def build_model2file(r_begin, r_end, b, e, bmask, emask, solve_file):
    statement = build_model(r_begin, r_end, b, e, bmask, emask)

    f = open(solve_file, "w")
    f.write(statement)
    f.close()

################################################################

################################################################
def call_solver(thread_num, solve_file, r_begin, r_end):
    m = read(solve_file)
    m.optimize()
    if m.Status == 2:
        return False
    elif m.Status == 3:
        return True
    else:
        print("unknown error!")
