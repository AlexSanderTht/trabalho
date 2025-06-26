"""from scipy.io import loadmat
import sympy as sp
import numpy as np

try:
    data = loadmat(r'IN_OUT_PA.mat')
    list_in, lista_out, P, M = [data_in for data_in in data['in']], [data_in for data_in in data['out']], 3, 2

    def calculate_list_in_volterra(list_in, P, M):
        list_in_volterra = []
        for in_index in range(len(list_in)):
            list_in_memo = []
            for p in range(1, P + 1):
                for m in range(0, M + 1):
                    if in_index - m < 0:
                        in_volterra = 0
                    else:
                        in_volterra = list_in[in_index - m][0]
                    list_in_memo.append(in_volterra**p)
            list_in_volterra.append(list_in_memo)
        return list_in_volterra

    X = calculate_list_in_volterra(list_in, P, M)
    in_volterra  = np.array([np.array(x).flatten() for x in X])
    out_array = np.array([np.array(y).flatten() for y in lista_out])
    in_volterra  = np.array([np.array(x).flatten() for x in X])
    out_array = np.array([np.array(y).flatten() for y in lista_out])
    X_bias = np.hstack([in_volterra, np.ones((in_volterra.shape[0], 1))])

    in_volterra  = np.array([np.array(x).flatten() for x in X])
    out_array = np.array([np.array(y).flatten() for y in lista_out])
    X_bias = np.hstack([in_volterra, np.ones((in_volterra.shape[0], 0))])
    W = np.linalg.pinv(X_bias) @ out_array
except Exception as e:
    print(e)"""