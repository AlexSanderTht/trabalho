# -*- coding: utf-8 -*-
"""
Created on Thu May  9 13:46:16 2019

@author: luiz.rocha & marcelo.filho
"""

from cx_Freeze import setup, Executable
from os import getcwd, path, environ
from opcode import __file__
#import distutils

<<<<<<< HEAD
<<<<<<< HEAD
=======

>>>>>>> Marcelo_Filho
"""
conda install pandas
conda install openpyxl
conda install pyodbc
conda install requests
conda install xlrd
conda install -c delichon pdf2image
conda install -c intel pywin32
conda install -c conda-forge pillow
conda install -c conda-forge pytesseract
conda install -c conda-forge cx_freeze=6.0.0
conda install -c conda-forge ezdxf
<<<<<<< HEAD
=======
>>>>>>> Luiz_Rocha

"tkinter","os","numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests",
                                        "pytesseract","zipfile"
'tkinter','os', "numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests","copy"
>>>>>>> Marcelo_Filho
"""

#Copiar e colar o comentário abaixo após a1fer_venv\scripts\activate
#pip install pywin32==224 xlrd Pillow openpyxl pyodbc pdf2image requests pytesseract pandas cx_Freeze-6.0-cp37-cp37m-win_amd64.whl
=======
>>>>>>> Luiz_Rocha
#pip install Pywin32==224, xlrd, Pillow
environ['TCL_LIBRARY'] = getcwd()+r"\DLL\tcl8.6"
environ['TK_LIBRARY'] = getcwd()+r"\DLL\tk8.6"

distutils_path = path.join(path.dirname(__file__), 'distutils') 
setup(name='A1Ferramentas',
    version='1.3.5',
    description='Executável com as ferramentas da A1. Contém A1Tip, A1Rev ,A1Listas ,A1Pro, A1Book, A1MatL, A1Load e A1RevPDF.',
<<<<<<< HEAD
<<<<<<< HEAD
    options={'build_exe': {'packages': ['tkinter','os', "numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests","copy"],
                           'include_files': [(distutils_path, 'distutils'),getcwd()+r"\DLL\sqlite3.dll",
=======

    options={'build_exe': {'packages': [],
                           'include_files': [(distutils_path, 'distutils'),getcwd()+r"\DLL\sqlite3.dll",getcwd()+r"\DLL\libcrypto-1_1-x64.dll",getcwd()+r"\DLL\libssl-1_1-x64.dll",
>>>>>>> Marcelo_Filho
                                             getcwd()+r"\DLL\tk8.6\tk86t.dll",getcwd()+r"\DLL\tcl8.6\tcl86t.dll", "Template_LME.xlsx","P:\APL\SEA\poppler-0.68.0","icons"],
=======
    options={'build_exe': {'packages': ["tkinter","os","numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests",
                                        "pytesseract","zipfile", 'ezdxf', 'matplotlib'], 
                           'include_files': [(distutils_path, 'distutils'), getcwd()+r"\DLL\sqlite3.dll", "Template_LME.xlsx", 'icons'],
>>>>>>> bf6e4dee34f28eba2e40a1af188be1f16c9d0845
                           'excludes' : ["distutils"]}},
    executables = [Executable(
                   script='a1ferramentas.py',
                   base="Win32GUI",
                   icon="icons/A1Ferramentas.ico"
                   )])