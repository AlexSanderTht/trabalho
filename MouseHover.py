# -*- coding: utf-8 -*-
"""
Created on Tue Dec  3 11:28:59 2019

@author: marcelo.filho
"""

import tkinter as tk

class MouseHover(object):
    '''
    create a tooltip for a given widget
    '''
    def __init__(self, widget, text='widget info'):
        self.widget = widget
        self.text = text
        self.widget.bind("<Enter>", self.enter)

    def enter(self, event=None):
        
        pos = (self.widget.winfo_rootx(),self.widget.winfo_rooty())
    
        x = y = 0
        x, y, cx, cy = self.widget.bbox("insert")
        x += pos(0) + 10 
        y += pos(1) + 155 
        # creates a toplevel window
        self.tw = tk.Toplevel(self.widget)
        # Leaves only the label and removes the app window
        self.tw.wm_overrideredirect(True)
        self.tw.wm_geometry("+%d+%d" % (x, y))
        label = tk.Label(self.tw, wraplength=330, text=self.text, justify='left',
                       background='#bceafd', relief='solid', borderwidth=1,  ##bceafd
                       font=("times", "12", "normal"))
        label.pack(ipadx=1)
        pos = (x, y)
        return pos
