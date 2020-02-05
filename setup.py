# -*- coding: utf-8 -*-
"""
Created on Thu May  9 13:46:16 2019

@author: luiz.rocha & marcelo.filho
"""

from cx_Freeze import setup, Executable
from os import path, environ
from opcode import __file__
#import distutils
environ['TCL_LIBRARY'] = "DLL/tcl8.6"
environ['TK_LIBRARY'] = "DLL/tk8.6"
<<<<<<< HEAD
<<<<<<< HEAD

# pip install numpy openpyxl xlrd pandas==0.25.3 pywin32==224 pyodbc Pillow pdf2image requests pytesseract python-docx ezdxf cx_Freeze-6.0-cp37-cp37m-win_amd64.whl

=======
#pip install Pywin32==224, xlrd, Pillow, pandas==0.25.3
>>>>>>> ffd3319a11cfd6ac59639239e5286b10b7f80efd
=======
#pip install Pywin32==224, xlrd, Pillow, pandas==0.25.3
>>>>>>> ffd3319a11cfd6ac59639239e5286b10b7f80efd
distutils_path = path.join(path.dirname(__file__), 'distutils') 
setup(name='A1Ferramentas',
    version='1.3.6',
    description='Executável com as ferramentas da A1.',
    options={'build_exe': {'packages': ["os","numpy","openpyxl","pandas","win32com","pyodbc", "webbrowser", "pdf2image","requests",
                                        "pytesseract","zipfile", 'ezdxf', 'copy'],
                           'includes':['tkinter'],
                           'include_files': [(distutils_path, 'distutils'), "DLL/sqlite3.dll", "DLL/libcrypto-1_1-x64.dll", "DLL/libssl-1_1-x64.dll",
                                             "DLL/tk8.6/tk86t.dll", "DLL/tcl8.6/tcl86t.dll", "Template_LME.xlsx","icons", 'a1_list_doc.xlsx', 'manuais'],
                           'excludes' : ["distutils"]}},
    executables = [Executable(
                   script='a1ferramentas.py',
                   base="Win32GUI",
                   icon="icons/A1Ferramentas.ico"
                   )])