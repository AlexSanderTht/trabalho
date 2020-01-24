# -*- coding: utf-8 -*-
"""
Created on Thu May  9 13:46:16 2019

@author: luiz.rocha & marcelo.filho
"""

from cx_Freeze import setup, Executable
from os import getcwd, path, environ
from opcode import __file__
#import distutils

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
<<<<<<< HEAD
=======
conda install -c conda-forge cx_freeze=6.0.0
conda install -c conda-forge ezdxf
>>>>>>> Luiz_Rocha
"""

#pip install Pywin32==224, xlrd, Pillow
environ['TCL_LIBRARY'] = getcwd()+r"\DLL\tcl8.6"
environ['TK_LIBRARY'] = getcwd()+r"\DLL\tk8.6"

distutils_path = path.join(path.dirname(__file__), 'distutils') 
setup(name='A1Ferramentas',
    version='1.3.4',
    description='Executável com as ferramentas da A1. Contém A1Tip, A1Rev ,A1Listas ,A1Pro, A1Book, A1MatL, A1Load e A1RevPDF.',
<<<<<<< HEAD
<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> Marcelo_Filho
    options={'build_exe': {'packages': ["tkinter","os","numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests",
                                        "pytesseract","zipfile"], 
                           'include_files': [(distutils_path, 'distutils'),getcwd()+r"\a1fer_venv\DLLs\sqlite3.dll", "Template_LME.xlsx",
=======
<<<<<<< HEAD
    options={'build_exe': {'packages': ["tkinter","os","numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests"], 
                           'include_files': [(distutils_path, 'distutils'),getcwd()+r"\DLL\sqlite3.dll",
                                             getcwd()+r"\DLL\tk8.6\tk86t.dll",getcwd()+r"\DLL\tcl8.6\tcl86t.dll", "Template_LME.xlsx",
>>>>>>> a2136f4f3351f85753544a35879dd37f040fccbf
=======
    options={'build_exe': {'packages': ["tkinter","os","numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests"], 
                           'include_files': [(distutils_path, 'distutils'),getcwd()+r"\DLL\sqlite3.dll",
                                             getcwd()+r"\DLL\tk8.6\tk86t.dll",getcwd()+r"\DLL\tcl8.6\tcl86t.dll", "Template_LME.xlsx",
>>>>>>> a2136f4f3351f85753544a35879dd37f040fccbf
                                             "poppler-0.68.0","icons"],
=======
    options={'build_exe': {'packages': ['tkinter','os', "numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests","copy"],
                           'include_files': [(distutils_path, 'distutils'),getcwd()+r"\DLL\sqlite3.dll",
                                             getcwd()+r"\DLL\tk8.6\tk86t.dll",getcwd()+r"\DLL\tcl8.6\tcl86t.dll", "Template_LME.xlsx","icons"],
>>>>>>> Luiz_Rocha
                           'excludes' : ["distutils"]}},
    executables = [Executable(
                   script='a1ferramentas.py',
                   base="Win32GUI",
                   icon="icons/A1Ferramentas.ico"
                   )
                  ]
)