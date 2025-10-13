#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy
import subprocess
import config_search
import tsbox

def sbox_layer(x, y, g):
    statement = []
    sbox = tsbox.tsbox

    size = 16
    for i in range(0, len(sbox)):
        var = []
        for j in range(0, size):
            if ((i >> j) & 0x1) == 1:
                var.append(x[j])
        for j in range(0, size):
            if ((sbox[i] >> j) & 0x1) == 1:
                var.append(y[j])

        if len(var) == 0:
            tmp = "0bin0"
        elif len(var) == 1:
            tmp = var[0]
        else:
            tmp = "BVXOR({}, {})".format(var[0], var[1])
            for j in range(2, len(var)):
                tmp = "BVXOR({}, {})".format(tmp, var[j])
        statement.append("{} = {}".format(g[i], tmp))

    tmp = ", ".join(["0bin0000000000000000@{}".format(v) for v in g])
    statement.append("BVGT(BVXOR(BVPLUS(17, {}), 0bin01000000000000000), 0bin00000000000000000)".format(tmp))
    return statement

def copy1(x, y, z):
    statement = []
    for i in range(0, len(x)):
        statement.append("{} = BVXOR({}, {})".format(x[i], y[i], z[i]))
    return statement

def eq(x, y):
    statement = []
    for i in range(0, len(x)):
        statement.append("{} = {}".format(x[i], y[i]))
    return statement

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

def body(r_begin, r_end, bv, ev, bmask, emask):
    statement = []
    all_var = []

    b_var = []
    e_var = []

    ws = config_search.ws

    x = var_declare("x", r_begin, ws)
    all_var.append(copy.deepcopy(x))
    y = var_declare("y", r_begin, ws)
    all_var.append(copy.deepcopy(y))
    b_var = copy.deepcopy(x) + copy.deepcopy(y)

    for r in range(r_begin, r_end):
        g = var_declare("g", r, 65536)
        all_var.append(copy.deepcopy(g))

        z = var_declare("z", r, ws)
        all_var.append(copy.deepcopy(z))

        x1 = var_declare("x", r + 1, ws)
        all_var.append(copy.deepcopy(x1))
        y1 = var_declare("y", r + 1, ws)
        all_var.append(copy.deepcopy(y1))

        statement += copy1(copy.deepcopy(y), copy.deepcopy(z), copy.deepcopy(x1))
        statement += eq(copy.deepcopy(x), copy.deepcopy(y1))
        statement += sbox_layer(copy.deepcopy(z), copy.deepcopy(x), copy.deepcopy(g))

        x = copy.deepcopy(x1)
        y = copy.deepcopy(y1)

    e_var = copy.deepcopy(x) + copy.deepcopy(y)

    statement += set_value(b_var, bv, bmask)
    statement += set_value(e_var, ev, emask)

    return statement, all_var

def build_model(r_begin, r_end, b, e, bmask, emask):
    statement = ""

    bst, all_var = body(r_begin, r_end, b, e, bmask, emask)

    statement += header(all_var)
    for st in bst:
        statement += "ASSERT({});\n".format(st)
    statement += trailer()
    return statement

def build_model2file(r_begin, r_end, b, e, bmask, emask, solve_file):
    statement = build_model(r_begin, r_end, b, e, bmask, emask)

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
