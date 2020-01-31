# -*- coding: utf-8 -*-
"""
Created on Thu May  9 13:46:16 2019

@author: luiz.rocha & marcelo.filho
"""

from cx_Freeze import setup, Executable
from os import path, environ
from opcode import __file__
#import distutils
#pip install Pywin32==224, xlrd, Pillow, python-docx
#"tkinter","os","numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests",
#                                        "pytesseract","zipfile", 'ezdxf', 'matplotlib', 'copy'
#Copiar e colar o comentário abaixo após a1fer_venv\scripts\activate
#pip install Pywin32 xlrd Pillow openpyxl pyodbc pdf2image requests pytesseract pandas cx_Freeze-6.0-cp37-cp37m-win_amd64.whl
environ['TCL_LIBRARY'] = "DLL/tcl8.6"
environ['TK_LIBRARY'] = "DLL/tk8.6"

distutils_path = path.join(path.dirname(__file__), 'distutils') 
setup(name='A1Ferramentas',
    version='1.3.5',
    description='Executável com as ferramentas da A1.',
    options={'build_exe': {'packages': ["tkinter","os","numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests",
                                        "pytesseract","zipfile", 'ezdxf', 'copy'],
                           'include_files': [(distutils_path, 'distutils'), "DLL/sqlite3.dll", "DLL/libcrypto-1_1-x64.dll", "DLL/libssl-1_1-x64.dll",
                                             "DLL/tk8.6/tk86t.dll", "DLL/tcl8.6/tcl86t.dll", "Template_LME.xlsx","icons", 'a1_list_doc.xlsx'],
                           'excludes' : ["distutils"]}},
    executables = [Executable(
                   script='a1ferramentas.py',
                   base="Win32GUI",
                   icon="icons/A1Ferramentas.ico"
                   )])