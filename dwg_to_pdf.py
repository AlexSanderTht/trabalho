# -*- coding: utf-8 -*-
"""
Created on Tue Aug 11 14:30:07 2020

@author: luiz.rocha
"""
from win32com.client import Dispatch
from os import listdir, path as ospath


path = r'P:\TRANSF\Nova pasta'
dsapp = Dispatch('DraftSight.Application')
dsapp.AbortRunningCommand()
dsapp.Visible = True
c=0
for file in listdir(path)[:]:
    file = ospath.join(path, file)
    if 'dwg' in file:
        dsdoc = dsapp.OpenDocument2(file, 0, 0)#Default, Default.
        name = dsdoc.GetSheets()[0].Name  # Model
        dsdoc.GetSheet(name).Activate()
        # alterar todos os textos para o text_type
        settings = dsapp.GetPrintManager()
        settings.SetSheets([name])
        settings.Printer = 'PDF'
        settings.Quality = 2  # Normal 300dpi
        settings.PaperSize = 'ISO_expand_A4_(297.00_x_210.00_MM)'
        settings.SetPrintMargins(0.5, 0.5, 0.5, 0.5)
        settings.Orientation = 0  # Portrait
        settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
        # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
        settings.scaleToFit = True
        settings.PrintOnCenter = True
        settings.PrintSheetLast = True
        pdf_file = file.replace(file[-4:], ".pdf")
        settings.PrintOut(1, pdf_file)  # N copies.
        dsapp.CloseDocument(dsdoc.GetPathName(), True)
    c+=1