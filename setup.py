# -*- coding: utf-8 -*-
"""
Created on Thu May  9 13:46:16 2019

@author: luiz.rocha
"""

import PyInstaller.__main__

PyInstaller.__main__.run([
    '--name=teste',
    '--onefile',
    '--windowed',
    '--icon=teste.ico',
    'teste.py',
])