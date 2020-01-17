# -*- coding: utf-8 -*-
"""
Created on Thu May  9 13:46:16 2019

@author: luiz.rocha
"""
"""
conda install -c conda-forge pandas
conda install -c conda-forge openpyxl
conda install -c intel pywin32
conda install -c conda-forge pyodbc
conda install -c conda-forge pdf2image
conda install -c conda-forge xlrd
conda install -c conda-forge pytesseract
conda install -c conda-forge pyinstaller
"""

import PyInstaller.__main__

PyInstaller.__main__.run(
        ['--name=a1ferramentas',
         '--onefile',
         '--windowed',
         '--version-file=1.5',
         'a1ferramentas.py',
         ])


"""
from cx_Freeze import setup, Executable
from os import getcwd, path, environ
from opcode import __file__
#import distutils
#pip install Pywin32==224, xlrd, Pillow
environ['TCL_LIBRARY'] = getcwd()+r"\a1fer_venv\tcl\tcl8.6"
environ['TK_LIBRARY'] = getcwd()+r"\a1fer_venv\tcl\tk8.6"

distutils_path = path.join(path.dirname(__file__), 'distutils') 
setup(name='A1Ferramentas',
    version='1.3.1',
    description='Executável com as ferramentas da A1. Contém A1Tip, A1Rev ,A1Listas ,A1Pro, A1Book, A1MatL, A1Load e A1RevPDF.',
    options={'build_exe': {'packages': ["tkinter","os","numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image"], 
                           'include_files': [(distutils_path, 'distutils'),getcwd()+r"\a1fer_venv\DLLs\sqlite3.dll", "Template_LME.xlsx",
                                             "poppler-0.68.0","icons"],
                           'excludes' : ["distutils"]}},
    executables = [Executable(
                   script='a1ferramentas.py',
                   base="Win32GUI",
                   icon="A1Ferramentas.ico"
                   )
                  ]
)
"""