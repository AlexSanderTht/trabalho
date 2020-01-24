# -*- coding: utf-8 -*-
"""
Created on Tue Jan 21 10:28:52 2020

@author: luiz.rocha
"""

def progress_bar(label, size, full_size=335, initial_size=60):
    for count in range(size+1):
        stats = count/size
        label.place(width=int(full_size*stats)+initial_size)
        label.configure(text=f'Status: {int(100*stats)}%')
        yield label.update()
        