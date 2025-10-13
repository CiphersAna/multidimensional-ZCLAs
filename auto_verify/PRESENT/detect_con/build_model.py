#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy
import subprocess

def hex2binstr(x, length):
    binstr = "0bin"
    for i in range(0, length):
        binstr += str((x >> (length - 1 - i)) & 0x1)
    return binstr

def sbox_single(x, y, g):
    statement = []

    size = 4
    sbox = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]

    for i in range(0, len(sbox)):
        var = []
        for j in range(0, size):
            if ((i >> j) & 0x1) == 1:
                var.append(x[j])
        for j in range(0, size):
            if ((sbox[i] >> j) & 0x1) == 1:
                var.append(y[j])

        if len(var) == 1:
            tmp = var[0]
        else:
            tmp = "BVXOR({}, {})".format(var[0], var[1])
            for j in range(2, len(var)):
                tmp = "BVXOR({}, {})".format(tmp, var[j])
        statement.append("{} = {}".format(g[i], tmp))

    tmp = ", ".join(["0bin0000@{}".format(v) for v in g])
    statement.append("BVGT(BVXOR(BVPLUS(5, {}), 0bin01000), 0bin00000)".format(tmp))
    return statement

def sbox_layer(x, y, g):
    statement = []
    for i in range(0, 16):
        statement += sbox_single(x[4 * i : (4 * i + 4)], y[4 * i : (4 * i + 4)], g[16 * i : (16 * i + 16)])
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

def header(all_var):
    statement = ""
    for var in all_var:
        substatement = ", ".join(var)
        statement += "{} : BITVECTOR(1);\n".format(substatement)
    return statement

def trailer():
    return "QUERY(FALSE);\nCOUNTEREXAMPLE;"

def set_mask(x, alpha):
    statement = []
    for i in range(0, len(x)):
        statement.append("{} = 0bin{}".format(x[i], alpha[i]))
    return statement

def set_value(d, b, bmask):
    di = d
    statement = []
    for j in range(0, len(di)):
        if bmask[j] == 1:
            statement.append("{} = 0bin{}".format(di[j], b[j]))
    orv = 0
    for j in range(0, len(di)):
        if bmask[j] == 1:
            orv = orv | (b[j])
    var = []
    for j in range(0, len(di)):
        if bmask[j] == 0:
            var.append(di[j])
    var.append("0bin{}".format(orv))
    if len(var) > 1:
        statement.append("({}) = 0bin1".format(" | ".join(var)))
    return statement

def set_middle(x, p, v):
    statement = []
    for i in range(0, len(p)):
        statement.append("{} = 0bin{}".format(x[p[i]], (v >> i) & 0x1))
    return statement

def connect(x, y, p):
    statement = []
    for i in range(0, 64):
        if i not in p:
            statement.append("{} = {}".format(x[i], y[i]))
    return statement

def body0(r_begin, r_end, bv, ev, bmask, emask, p):
    statement = []
    all_var = []

    pp = p[1]
    v = p[2]

    b_var = []
    e_var = []

    x = var_declare("x", r_begin, 64)
    all_var.append(copy.deepcopy(x))
    b_var = copy.deepcopy(x)

    for r in range(r_begin, 3):

        g = var_declare("g", r, 256)
        all_var.append(copy.deepcopy(g))

        x1 = var_declare("x", r + 1, 64)
        all_var.append(copy.deepcopy(x1))

        px1 = pbox_layer(x1)
        statement += sbox_layer(x, px1, g)

        x = copy.deepcopy(x1)

    e_var = copy.deepcopy(x)

    statement += set_value(b_var, bv, bmask)
    statement += set_middle(e_var, pp, v)

    return statement, all_var

def body1(r_begin, r_end, bv, ev, bmask, emask, p):
    statement = []
    all_var = []

    b_var = []
    e_var = []

    pp = p[1]
    v = p[2]

    x = var_declare("x", 3, 64)
    all_var.append(copy.deepcopy(x))
    b_var = copy.deepcopy(x)

    for r in range(3, r_end):

        g = var_declare("g", r, 256)
        all_var.append(copy.deepcopy(g))

        x1 = var_declare("x", r + 1, 64)
        all_var.append(copy.deepcopy(x1))

        if r == (r_end - 1):
            px1 = x1
        else:
            px1 = pbox_layer(x1)
        statement += sbox_layer(x, px1, g)

        x = copy.deepcopy(x1)

    e_var = copy.deepcopy(x)

    statement += set_middle(b_var, pp, v)
    statement += set_value(e_var, ev, emask)

    return statement, all_var

def body(r_begin, r_end, bv, ev, bmask, emask, p):
    if p[0]:
        return body0(r_begin, r_end, bv, ev, bmask, emask, p)
    else:
        return body1(r_begin, r_end, bv, ev, bmask, emask, p)

def build_model(r_begin, r_end, b, e, bmask, emask, p):
    statement = ""

    bst, all_var = body(r_begin, r_end, b, e, bmask, emask, p)

    statement += header(all_var)
    for st in bst:
        statement += "ASSERT({});\n".format(st)
    statement += trailer()
    return statement

def build_model2file(r_begin, r_end, b, e, bmask, emask, solve_file, p):
    statement = build_model(r_begin, r_end, b, e, bmask, emask, p)

    f = open(solve_file, "w")
    f.write(statement)
    f.close()

################################################################
################################################################

def call_solver(thread_num, solve_file, r_begin, r_end):
    stp_parameters = ["stp", "--CVC", "--cryptominisat", "--thread", str(thread_num), solve_file]
    res = subprocess.check_output(stp_parameters)
    res = res.replace("\r", "")[0:-1]
    return True if res == "Valid." else False
