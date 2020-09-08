# -*- coding: utf-8 -*-
"""
Created on Thu Jul 11 18:18:58 2019
pdfam
@author: luiz.rocha
@author: marcelo.filho
"""
from os import startfile
from tkinter import (messagebox, Tk, Canvas, Button, Toplevel, Label, Radiobutton, StringVar, LabelFrame, PhotoImage)
from tkinter.filedialog import askdirectory
from win32com.shell import shell, shellcon #Para verificar o nome do usuário
#from pyodbc import connect
#Blibiotecas da A1
from a1ferramentas_a1book import new_book
from a1ferramentas_a1load import ler, Autoriza, merge
#from a1ferramentas_a1_fluxodoc import A1_FluxoDoc
from a1ferramentas_a1listdoc import a1_list_doc
from a1ferramentas_a1verify import a1_verify
import webbrowser
#from pandas import ExcelFile
#from a1ferramentas_ToolTip import CreateToolTip #Permite a criação de tooltips sob os botões, eliminando necessidade de textos fixos
#getcwd() -> 'U:\\Programas\\Python\\a1ferramentas'
#askdirectory() -> 'U:/Programas/Python/a1ferramentas'

"""
https://a1.hom.greendocs.net/api/v2/items?NomeDocumento=C-07-835462-024-C-DRW-0051&TipoItem=30029&Campos={"Cliente_Doc_Externo":"ANDRITZ",
"Aprovacao_do_Cliente_":"Não"}&RevisaoDocumento=15&AtividadeInicial=Disponivel_para_informacao&ID_Processo=30036
"""

def a1fer_open():
    startfile(exe_path + "manuais\\manual_a1ferramentas\\manual_a1ferramentas.pptx")

#A seguinte função pega o nome do usuário e gera o e-mail para posterior uso
def GetUser():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    usuario = user[9:-8]     #+"@a1.ind.br" #Caso o e-mail seja requerido
    return usuario

def a1web_open(): #Abre a aplicação web

    try: #Tenta no mozilla
        fire = "C:\\Program Files\\Mozilla Firefox\\firefox.exe"
        webbrowser.Mozilla(fire).open("ferramentas.a1.ind.br/")
    except:
        try: #Tenta no google
            chrome = 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe %s'
            webbrowser.get(chrome).open("ferramentas.a1.ind.br/")
        except: #Vai no dinossauro
            webbrowser.open("ferramentas.a1.ind.br/")

def a1book_open():
    """
    Abre a janela do A1Book.
    """
    def sel_path():
        nonlocal path
        path = askdirectory()
        if path != "":
            f3_l1.config(text="Pasta: "+path.split("/")[-1])
        else:
            f3_l1.config(text="Selecione a pasta com os arquivos do excel.")
    
    def gerar_doc():
        tipo_lista = sel_lista.get()
        if tipo_lista == "":
            messagebox.showinfo("Aviso", "Informe um tipo de lista!")
            return
        saveas = new_book(path, tipo_lista)
        if saveas != None:
            messagebox.showinfo("Aviso", f"Arquivo de lista {tipo_lista} foi criado com sucesso!")
            startfile(saveas)
    
    #GUI A1Listas.
    sel_lista = StringVar()
    path = ""
    frame5 = Toplevel()
    frame5.resizable(False,False)
    frame5.title("A1Book")
    frame5.focus_set()
    frame5.grab_set()
    frame5.iconbitmap(exe_path+"icons\A1Ferramentas.ico")
    bg5 = Canvas(frame5, bg="white", width=400, height=125)
    f3_lf1 = LabelFrame(frame5, text="Arquivos")
    f3_lf1.place(width=400,height=60,x=0,y=0)
    f3_b1 = Button(f3_lf1, text="...", command=sel_path)
    f3_b1.place(width=20, height=20, x=0, y=0)
    f3_l1 = Label(f3_lf1, text="Selecione a pasta com os arquivos do excel.", bg="#f58c32", anchor="nw")
    f3_l1.place(width=300, height=20, x=20, y=0)
    f3_b3 = Button(f3_lf1, text="Gerar", command=gerar_doc)
    f3_b3.place(width=100, height=40, x=295, y=0)
    f3_lf2 = LabelFrame(frame5, text="Opções")
    f3_lf2.place(width=400,height=60,x=0,y=60)
    f3_r0 = Radiobutton(f3_lf2, text="Listas do Comos", anchor="nw",variable=sel_lista, value="Comos")
    f3_r0.place(height=20,x=0,y=20)
    f3_r1 = Radiobutton(f3_lf2, text="Outras Listas", anchor="nw",variable=sel_lista, value="Outros")
    f3_r1.place(height=20,x=135,y=20)
    bg5.pack()
    frame5.mainloop()


def a1_load_open():

    if Autoriza() == True:
        def read():
                ler()
        def abrir_padrao():
            try:
                startfile("P:/PRJ/OS/CC 060-314 Padrões_de_Suporte_de_Tubulação/05_Mecanica/01_CADERNO DE SUPORTE PADRÃO/DC POR SUPORTE.xlsx")
            except:
                str_warning = "Você não tem acesso ao arquivo padrão pela rede, ou o documento não se encontra mais em: "
                str_warning += "P:/PRJ/OS/CC 060-314 Padrões_de_Suporte_de_Tubulação/05_Mecanica/01_CADERNO DE SUPORTE PADRÃO/DC POR SUPORTE.xlsx contate o setor de suportação"
                messagebox.showinfo("Aviso", str_warning)
                return
        frame7 = Toplevel()
        frame7.resizable(False,False)
        frame7.title("A1_LOAD")
        frame7.focus_set()
        frame7.grab_set()
        frame7.iconbitmap(exe_path+"icons\A1ferramentas.ico")
        w = 200 # Largura da tela da interface
        h = 250 # Altura da tela da interface
        f7_bg = Canvas(frame7, bg="white", width=w, height=h)
        # Altura e largura da tela em que o programa está rodando
        ws = root.winfo_screenwidth() # largura da tela
        hs = root.winfo_screenheight() # altura da tela
        # Calcula o centro da tela
        x = (ws/2) - (w/2)
        y = (hs/2) - (h/2)
        # Posiciona o centro da interface no centro da tela
        frame7.geometry('%dx%d+%d+%d' % (w, h, x, y))
        f7_lf1 = LabelFrame(frame7)
        f7_lf1.place(width=w,height=h,x=0,y=0)
        f7_b1 = Button(f7_lf1, text="LOAD", command=read, bg="#f58c32")
        f7_b1.place(width=100, height=40, x=5, y=200)

        #Selecione um arquivo Excel na extenção .XLSX após pressionar o botão abaixo e então basta realizar o login do greendocs que o seu download será iniciado!
        f7_l1 = Label(f7_lf1, wraplength=187, text="INSTRUÇÕES: \n1. Escolha uma pasta;\n2.Crie uma lista de suportes;\n3.Pressione o botão verde abaixo;"+
                   "\n4.Insira a lista de suportes desejados no arquivo da planilha .XLSX no padrão ->\n5.Salvar as alterações na aba 'FILTRO DE SELEÇÃO'"+
                   "\n6.O download será realizado na pasta escolhida após pressionar o botão LOAD.",bg="#f58c32", justify="left",anchor="nw")
        f7_b2 = Button(f7_lf1, text="Padrão", command=abrir_padrao, bg="green")
        f7_b2.place(width=55, height=15, x=113, y=99)
        f7_b3 = Button(f7_lf1, text="Gerar Book", command=merge, bg="#f58c32")
        f7_b3.place(width=80, height=40, x=110, y=200)
        f7_l1.place(x=5,y=5)
        f7_bg.pack()
        frame7.mainloop()
    else:
        messagebox.showinfo("Aviso", "Você não tem autorização para utilizar esse recurso no momento!")
        frame7.destroy()


def a1_ListDoc_open():
    a1_list_doc()
    
def a1_verify_open():
    a1_verify(exe_path)

    
class Explica(object):
    '''
    Explica qual a funcionalidade do botão quando o usuário posiciona o mouse sobre seu respectivo botão, o formato para inclusão de novo botão é:
        
        Variável do botão = Explica(b2, "Revisa as alterações entre dois arquivos com o mesmo template  e faz uma marcação nas mudanças.")
        ONDE:
            b2 é o botão desejado
            e a string seguinte é o texto que explica o funcionamento do botão
    '''
    def __init__(self, widget, text='widget info'): #Inicia a classe com os comportamentos de entrada e saída
        self.widget = widget
        self.text = text
        self.widget.bind("<Enter>", self.enter) #Comportamento de quando o cursor do mouse entra no botão
        self.widget.bind("<Leave>", self.close) #Comportamento de quando o cursor do mouse sai do botão
        
    def enter(self, event=None):
        lf4 = LabelFrame(root) #Recria o labelFrame 3
        lf4.place(width=360,height=50,x=0,y=100) #Posiciona o LabelFrame 3
        lb0 = Label(lf4, wraplength=350, text=self.text, justify='left', 
                       background="#f58c32", relief='solid', borderwidth=1,
                       font=("times", "11", "normal"), fg="#FFFFFF") #Escreve a mensagem explicativa e escreve no label0 desse frame
        lb0.place(width=350, height=40, x = 2.5, y = 2.5) #Posiciona o Frame

    def close(self, event=None):
        lf4 = LabelFrame(root)
        lf4.place(width=360,height=50,x=0,y=100)
        lb0 = Label(lf4, wraplength=350, text="Posicione o cursor sobre um botão para visualizar aqui sua funcionalidade", justify='left',
                    background='#e5e5e5', relief='solid', borderwidth=1,
                    font=("times", "11", "normal"))
        lb0.place(width=350, height=40, x = 2.5, y = 2.5)
#GUI Principal.
Usuario = GetUser()
root = Tk()
exe_path = ''
with open('P:/APL/SEA/A1Ferramentas/exe_path.txt') as file:
    exe_path = file.readline()
root.resizable(False,False)
root.title("A1Ferramentas, Olá "+ Usuario)
root.iconbitmap(exe_path+"icons/A1Ferramentas.ico")
w = 360 # Largura da tela da interface
h = 150 # Altura da tela da interface
bg = Canvas(root, bg="white", width=w, height=h)
# Altura e largura da tela em que o programa está rodando
ws = root.winfo_screenwidth() # largura da tela
hs = root.winfo_screenheight() # altura da tela
# Calcula o centro da tela
x = (ws/2) - (w/2)
y = (hs/2) - (h/2)
# Posiciona o centro da interface no centro da tela
root.geometry('%dx%d+%d+%d' % (w, h, x, y))
#Importando as imagens dos botões

A1Web = PhotoImage(file = exe_path+"icons/btnA1Web.png")
A1Book = PhotoImage(file = exe_path+"icons/btnA1Book.png")
A1Load = PhotoImage(file = exe_path+"icons/btnA1Load.png")
A1Manual = PhotoImage(file = exe_path+"icons/btnA1Manual.png")
A1ListDoc = PhotoImage(file = exe_path+"icons/btnA1ListDoc.png")
A1Verify = PhotoImage(file = exe_path+"icons/A1Verify.png")

lf1 = LabelFrame(root)
lf1.place(width=360,height=100,x=0,y=0)

b0 = Button(lf1)
b0.config(image=A1Web, command=a1web_open, width="100", height="40", bd=0)
b0.place(x=7, y=4)
button9_ttp = Explica(b0, "Abre o A1Web que contém as ferramentas: A1RoboDoc, A1Rev, A1RevPDF, A1MatList e A1Tip.")
b1 = Button(lf1)
b1.config(image=A1Book, command=a1book_open, width="100", height="40", bd=0)
b1.place(x=128, y=4)
button1_ttp = Explica(b1, "Agrupa as planilhas de vários arquivos do excel em um único arquivo.")
b2 = Button(lf1)
b2.config(image=A1Load, command=a1_load_open, width="100", height="40", bd=0)
b2.place(x=7, y=50)
button2_ttp = Explica(b2, "Realiza download automático de documentos do Greendocs provenientes de uma pasta do Excel.")
b3 = Button(lf1)
b3.config(image=A1Manual, command=a1fer_open, width="100", height="40", bd=0)
b3.place(x=247, y=4)
button3_ttp = Explica(b3, "Abre o manual do a1ferramentas.")

b4 = Button(lf1)
b4.config(image=A1ListDoc, command=a1_ListDoc_open, width="100", height="40", bd=0)
b4.place(x=128, y=50)
button4_ttp = Explica(b4, "Abre o a1ListDoc para gerar listas de documentos e realizar Uploads no GreenDocs.")
b5 = Button(lf1)
b5.config(image=A1Verify, command=a1_verify_open, width="100", height="40", bd=0)
b5.place(x=247, y=50)
button5_ttp = Explica(b5, "Abre o a1Verify para verificar Falhas em PDF´s.")
lf4 = LabelFrame(root)
lf4.place(width=360,height=50,x=0,y=100)
lb0 = Label(lf4, wraplength=350, text="Selecione um botão para visualizar aqui sua funcionalidade", justify='left',
                       background='#e5e5e5', relief='solid', borderwidth=1,
                       font=("times", "11", "normal"))
lb0.place(width=350, height=40, x = 2.5, y = 2.5)

messagebox.showinfo("Aviso!","As ferramentas estão em processo de migração e encontram-se disponíveis na Web! Se sentir falta de alguma ferramenta acesse através do botão A1Web!")

bg.pack()
root.mainloop()