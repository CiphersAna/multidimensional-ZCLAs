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

def verify_sbox(x, y):
    xx = (x[3] << 3) ^ (x[2] << 2) ^ (x[1] << 1) ^ (x[0] << 0)
    yy = (y[3] << 3) ^ (y[2] << 2) ^ (y[1] << 1) ^ (y[0] << 0)

    sbox = [0xC, 0x5, 0x6, 0xB, 0x9, 0x0, 0xA, 0xD, 0x3, 0xE, 0xF, 0x8, 0x4, 0x7, 0x1, 0x2]

    return True if sbox[xx] == yy else False

def verify_sbox_layer(x, y):
    flag = True
    for i in range(0, 16):
        if not verify_sbox(x[(4 * i) : (4 * i + 4)], y[(4 * i) : (4 * i + 4)]):
            flag = False
            break
    return flag

def verify_sbox_layer_mfold(x, y, m):
    flag = True
    for i in range(0, m):
        if not verify_sbox_layer(x[i], y[i]):
            flag = False
            break
    return flag

def verify_xor_layer(x, k, y):
    for i in range(0, len(x)):
        if (y[i] != (x[i] ^ k[i])):
            return False
    return True

def verify_xor_layer_mfold(x, k, y, m):
    flag = True
    for i in range(0, m):
        if not verify_xor_layer(x[i], k[i], y[i]):
            flag = False
            break
    return flag

def verify_pbox(x):
    pbox = [0, 16, 32, 48, 1, 17, 33, 49, 2, 18, 34, 50, 3, 19, 35, 51, \
        4, 20, 36, 52, 5, 21, 37, 53, 6, 22, 38, 54, 7, 23, 39, 55, \
        8, 24, 40, 56, 9, 25, 41, 57, 10, 26, 42, 58, 11, 27, 43, 59, \
        12, 28, 44, 60, 13, 29, 45, 61, 14, 30, 46, 62, 15, 31, 47, 63]
    y = [0 for i in range(0, 64)]
    for i in range(0, 64):
        y[i] = x[pbox[i]]
    return y

def verify_pbox_mfold(x, m):
    y = []
    for i in range(0, m):
        y.append(verify_pbox(x[i]))
    return y

def get_dict(res):
    tmp = res.split(" );\n")
    tmp = tmp[ : -1]
    value_dict = dict()
    for t in tmp:
        t = t.replace("ASSERT( ", "")
        x0, x1 = t.split(" = 0b")
        value_dict[x0] = int(x1)
    return value_dict

def get_value(var, value_dict):
    x = [[0 for i in range(0, len(var[0]))] for m in range(0, len(var))]
    for m in range(0, len(var)):
        for i in range(0, len(var[0])):
            x[m][i] = value_dict[var[m][i]]
    return x

def verify_solution(res, r_begin, r_end):
    value_dict = get_dict(res)
    m = 2

    x = get_value(var_declare_mfold("x", r_begin, 64, m), value_dict)

    for r in range(r_begin, r_end):
        k = get_value(var_declare_mfold("k", r, 64, m), value_dict)
        y = get_value(var_declare_mfold("y", r, 64, m), value_dict)
        flag = verify_xor_layer_mfold(x, k, y, m)
        assert(flag)

        x1 = get_value(var_declare_mfold("x", r + 1, 64, m), value_dict)
        px1 = verify_pbox_mfold(x1, m)
        flag = verify_sbox_layer_mfold(y, px1, m)
        assert(flag)
        x = copy.deepcopy(x1)

    k = get_value(var_declare_mfold("k", r_end, 64, m), value_dict)
    y = get_value(var_declare_mfold("y", r_end, 64, m), value_dict)
    flag = verify_xor_layer_mfold(x, k, y, m)
    assert(flag)

    print("verify pass")

################################################################

def call_solver(thread_num, solve_file, r_begin, r_end):
    stp_parameters = ["stp", "--CVC", "--cryptominisat", "--thread", str(thread_num), solve_file]
    res = subprocess.check_output(stp_parameters)
    res = res.replace("\r", "")[0:-1]
    #print(res)
    #if (res != "Valid."):
    #    verify_solution(res, r_begin, r_end)
    return True if res == "Valid." else False
