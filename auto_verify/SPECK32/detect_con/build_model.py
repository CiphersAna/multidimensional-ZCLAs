#!/usr/bin/python
# -*- coding: UTF-8 -*-

import copy
import subprocess
import config_search

def branch(x, k, y):
    statement = []
    for i in range(0, len(x)):
        sub = "{} = BVXOR({}, {})".format(y[i], x[i], k[i])
        statement.append(sub)
    return statement

# left circular shifts
def lcs_layer(x, l):
    y = ["" for i in range(0, len(x))]
    for i in range(0, len(x)):
        y[(i + l) % len(x)] = x[i]
    return y

# right circular shifts
def rcs_layer(x, l):
    y = ["" for i in range(0, len(x))]
    for i in range(0, len(x)):
        y[(i - l) % len(x)] = x[i]
    return y

def add_layer(a, b, c, v):
    statement = []
    b_exps = [[-1, -1, -1, -1, -1],
            [0, 1, 1, -1, -1],
            [0, 1, -1, 1, -1],
            [0, -1, 1, 1, -1],
            [0, 1, -1, -1, 1],
            [0, -1, 1, -1, 1],
            [0, -1, -1, 1, 1],
            [-1, 1, 1, 1, 1],
            [1, 0, 1, -1, 0],
            [1, 0, -1, 1, 0],
            [1, 1, 0, 0, -1],
            [1, -1, 0, 0, 1]]

    for i in range(0, len(a)):
        s = [v[i + 1], c[i], b[i], a[i], v[i]]
        for b_exp in b_exps:
            subs = []
            for j in range(0, 5):
                if b_exp[j] == -1:
                    subs.append("(~{})".format(s[j]))
                elif b_exp[j] == 1:
                    subs.append("({})".format(s[j]))
            statement.append("{} = 0bin1".format(" | ".join(subs)))
    statement.append("{} = 0bin0".format(v[len(a)]))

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

def set_middle(x, p, v):
    statement = []
    for i in range(0, len(p)):
        statement.append("{} = 0bin{}".format(x[p[i]], (v >> i) & 0x1))
    return statement

def body0(r_begin, r_end, bv, ev, bmask, emask, p):
    statement = []
    all_var = []

    b_var = []
    e_var = []

    pp = p[1]
    v = p[2]

    ws = config_search.ws

    x = var_declare("x", r_begin, ws)
    all_var.append(copy.deepcopy(x))
    y = var_declare("y", r_begin, ws)
    all_var.append(copy.deepcopy(y))
    b_var = copy.deepcopy(x) + copy.deepcopy(y)

    for r in range(r_begin, 2):
        sy = rcs_layer(copy.deepcopy(y), config_search.alpha)

        g = var_declare("g", r, ws + 1)
        all_var.append(copy.deepcopy(g))

        z = var_declare("z", r, ws)
        all_var.append(copy.deepcopy(z))
        w = var_declare("w", r, ws)
        all_var.append(copy.deepcopy(w))

        x1 = var_declare("x", r + 1, ws)
        all_var.append(copy.deepcopy(x1))
        y1 = var_declare("y", r + 1, ws)
        all_var.append(copy.deepcopy(y1))

        sx1 = rcs_layer(copy.deepcopy(x1), config_search.beta)

        statement += branch(copy.deepcopy(x), copy.deepcopy(z), copy.deepcopy(sx1))
        statement += add_layer(copy.deepcopy(sy), copy.deepcopy(z), copy.deepcopy(w), copy.deepcopy(g))
        statement += branch(copy.deepcopy(w), copy.deepcopy(x1), copy.deepcopy(y1))


        x = copy.deepcopy(x1)
        y = copy.deepcopy(y1)

    e_var = copy.deepcopy(x) + copy.deepcopy(y)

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

    ws = config_search.ws

    x = var_declare("x", 2, ws)
    all_var.append(copy.deepcopy(x))
    y = var_declare("y", 2, ws)
    all_var.append(copy.deepcopy(y))
    b_var = copy.deepcopy(x) + copy.deepcopy(y)

    for r in range(2, r_end):
        sy = rcs_layer(copy.deepcopy(y), config_search.alpha)

        g = var_declare("g", r, ws + 1)
        all_var.append(copy.deepcopy(g))

        z = var_declare("z", r, ws)
        all_var.append(copy.deepcopy(z))
        w = var_declare("w", r, ws)
        all_var.append(copy.deepcopy(w))

        x1 = var_declare("x", r + 1, ws)
        all_var.append(copy.deepcopy(x1))
        y1 = var_declare("y", r + 1, ws)
        all_var.append(copy.deepcopy(y1))

        sx1 = rcs_layer(copy.deepcopy(x1), config_search.beta)

        statement += branch(copy.deepcopy(x), copy.deepcopy(z), copy.deepcopy(sx1))
        statement += add_layer(copy.deepcopy(sy), copy.deepcopy(z), copy.deepcopy(w), copy.deepcopy(g))
        statement += branch(copy.deepcopy(w), copy.deepcopy(x1), copy.deepcopy(y1))


        x = copy.deepcopy(x1)
        y = copy.deepcopy(y1)

    e_var = copy.deepcopy(x) + copy.deepcopy(y)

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

def call_solver(thread_num, solve_file, r_begin, r_end):
    stp_parameters = ["stp", "--CVC", "--cryptominisat", "--thread", str(thread_num), solve_file]
    res = subprocess.check_output(stp_parameters)
    res = res.replace("\r", "")[0:-1]
    #print(res)
    #if (res != "Valid."):
    #    verify_solution(res, r_begin, r_end)
    return True if res == "Valid." else False
