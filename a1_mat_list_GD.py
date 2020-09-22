# -*- coding: utf-8 -*-
"""
Created on Fri Aug 28 08:00:50 2020

@author: marcelo.filho
"""

import sys
from PyQt5.QtWidgets import (QWidget, QLabel, QApplication, QPushButton, QLineEdit, QCheckBox,
                             QComboBox, QRadioButton, QMessageBox, QSpinBox, QTextEdit, QListWidget, 
                             QDesktopWidget, QHBoxLayout, QVBoxLayout, QFormLayout, QSlider, QTableWidget,
                             QTableWidgetItem, QAbstractItemView, QTabWidget, QMainWindow, QAction,
                             QFileDialog, QFontDialog, QColorDialog, QGridLayout, QProgressBar,QToolButton)
from PyQt5.QtGui import QPixmap, QFont, QIcon #Permite imprimir imagens na tela e alterar a fonte
from PyQt5.QtCore import QTimer, Qt, QSize
from a1ferramentas_a1listdoc import auth_gd, GetUser
from requests import get #Importa a biblioteca para API´s

font = QFont("Tahoma",10) #Cria fonte padrão
font_gnd = QFont("Tahoma",12) # Definição da fonte a ser utilizada
oss = ["","2121","2140"]
cods = ["","BPL-{os}",""]
areas = ["sim","Todas"]
areas_e = []

class Window(QWidget): #QWidget
    def __init__(self):
        super().__init__()
        self.resize(450, 450)
        self.center()
        self.setWindowTitle(f"A1_Mat_List, olá {GetUser()}")
        self.UI()
    
    def UI(self):
        vbox = QVBoxLayout()
        self.form = QFormLayout()
        self.txt_os = QLabel("Selecione a OS: ")
        self.txt_os.setFont(font)
        self.cmb_os = QComboBox(self)
        self.cmb_os.addItems(oss)
        self.cmb_os.resize(150,40)
        self.txt_cod = QLabel("Selecione Lista a revisar: ")
        self.txt_cod.setFont(font)
        self.cmb_cod = QComboBox(self)
        self.cmb_cod.addItems(oss)
        self.cmb_os.resize(150,40)
        #self.list_area_t.doubleClicked.connect(self.add_e)
        
        self.txt_lista = QLabel("Insira o nome da LMT: ")
        self.txt_lista.setFont(font)
        self.edit_lista = QLineEdit()
        self.edit_lista.setPlaceholderText("Insira o nome do arquivo da LMT")
        
        # Cria área das boxes
        self.hd = QHBoxLayout()
        self.txt_area_t = QLabel("Áreas disponiveis:        ")
        self.txt_area_t.setFont(font)
        self.list_area_t = QListWidget(self) #Todas as áreas
        self.list_area_t.addItems(areas) #Adiciona a lista de áreas
        self.list_area_t.setDisabled(True) # Deixa inacesível até o usuário escolher a OS
        self.list_area_t.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.txt_area_e = QLabel("Áreas escolhidas:")
        self.txt_area_e.setFont(font)
        self.list_area_e = QListWidget(self) #Todas as áreas
        self.list_area_e.setDisabled(True) # Deixa inacesível até o usuário escolher a OS
        #self.list_area_e.doubleClicked.connect(self.add_t)
        self.list_area_e.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.cmb_os.currentTextChanged.connect(self.aval_area)
        self.btn_gera = QPushButton("Gerar Pré Lista")
        self.btn_gera.clicked.connect(self.gera_pre_lmt)
        self.btn_gera.setStyleSheet("background-color:orange;font-size:16")
        
        self.txt_areas = QHBoxLayout()
        self.txt_areas.addWidget(self.txt_area_t,58)
        self.txt_areas.addWidget(self.txt_area_e,42)
        
        self.vbtn = QVBoxLayout()
        self.btn_adde = QToolButton()
        self.btn_adde.setIcon(QIcon("P:/APL/SEA/A1Ferramentas/icons/next.png"))
        self.btn_adde.setIconSize(QSize(24,24))
        self.btn_adde.setToolTip("Adiciona para lista da esquerda")
        self.btn_adde.clicked.connect(self.add_e)
        
        self.btn_addt = QToolButton()
        self.btn_addt.setIcon(QIcon("P:/APL/SEA/A1Ferramentas/icons/previous.png"))
        self.btn_addt.setIconSize(QSize(24,24))
        self.btn_addt.setToolTip("Adiciona para lista da direita")
        self.btn_addt.clicked.connect(self.add_t)
        
        self.vbtn.addWidget(self.btn_adde)
        self.vbtn.addWidget(self.btn_addt)
        
        self.hd.addStretch()
        self.hd.addWidget(self.list_area_t,45)
        self.hd.addLayout(self.vbtn,10)
        self.hd.addWidget(self.list_area_e,45)
        self.hd.addStretch()
        #Criando o form:
        self.form.setSpacing(25)
        self.form.addRow(self.txt_os,self.cmb_os)
        self.form.addRow(self.txt_cod,self.cmb_cod)
        self.form.addRow(self.txt_lista,self.edit_lista)
        self.form.addRow(self.txt_areas)
        self.form.addRow(self.hd)
        self.form.addRow(self.btn_gera)
        
        #Widgets da aba pré-lista (erros ou tabela)
        self.text_box = QTextEdit()
        self.btn_gera = QPushButton("Gerar LMT final")
        self.btn_gera.clicked.connect(self.gera_lmt)
        
        ############################Criando abas##############################
        self.tabs = QTabWidget()
        self.tab1 = QWidget()
        self.tab2 = QWidget()
        self.tabs.addTab(self.tab1,"INSIRA OS PARÂMETROS")
        self.tabs.addTab(self.tab2,"PRÉ-LISTA")
        
        self.tab1.setLayout(self.form) # Adicionando as aulas para a tab1
        
        vbox.addWidget(self.tabs)
        
        self.setLayout(vbox)
        self.show()
        
    def center(self): #Função que centraliza a interface
        qr = self.frameGeometry() #Define um frame com geometria
        cp = QDesktopWidget().availableGeometry().center() #Encontra ponto central
        qr.moveCenter(cp) #Move ao centro
        self.move(qr.topLeft()) #Seta a origem no canto superior esquerdo da tela

    #Aula 09 - Menu
    def saindo(self):
        mbox = QMessageBox.information(self,"Aviso","Você realmente deseja sair?",QMessageBox.Yes|QMessageBox.No,QMessageBox.No)
        if mbox == QMessageBox.Yes:
            sys.exit()
    
    def aval_area(self):
        print("Habilita")
        self.list_area_t.setEnabled(True)
        self.list_area_e.setEnabled(True)
        
    def gera_pre_lmt(self):
        tipo_item = 30029
        if tipo_item == 30029:
            projeto = 30020
        url1 = (f'https://greendocs.a1.ind.br/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
                '{16:"0|_|Documentos - Verificação DH - Execução"}')
        req = get(url1,auth=auth_gd())
        
        pass
    
    def gera_lmt(self):
        pass
    
    def add_e(self):
        global areas, areas_e
        for sel_item in self.list_area_t.selectedItems():
            self.list_area_e.addItem(sel_item.text())
            self.list_area_t.takeItem(self.list_area_t.currentRow())
    
    def add_t(self):
        global areas, areas_e
        for sel_item in self.list_area_e.selectedItems():
            self.list_area_t.addItem(sel_item.text())
            self.list_area_e.takeItem(self.list_area_e.currentRow())#sel_item.text())
        
# Inicia a aplicação
def main():
    App = QApplication(sys.argv)
    Window()
    #window.start()
    sys.exit(App.exec_())
    
if __name__ == '__main__':
    main()