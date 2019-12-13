# -*- coding: utf-8 -*-
"""
Created on Thu Jul 11 18:18:58 2019

@author: luiz.rocha
@author: marcelo.filho
"""
'#F37B15'

from os import startfile, getcwd
<<<<<<< HEAD
from tkinter import (messagebox, Tk, ttk, Canvas, Button, Toplevel, Label, Radiobutton, IntVar, Checkbutton, Entry, StringVar, LabelFrame, Scrollbar,
=======
from tkinter import (messagebox, Tk, ttk, Canvas, Button, Toplevel, Label, Radiobutton, IntVar, Checkbutton, Entry, StringVar, LabelFrame, Scrollbar, 
>>>>>>> bf4ce438cae63a3683b9fd10d310ecae4c9d616d
                     Listbox, PhotoImage)
from tkinter.filedialog import askdirectory, askopenfilename
from PIL import Image, ImageTk
#Blibiotecas da A1
from a1ferramentas_a1rev import carregar_excel, revisar_excel, verifica_valor, fc_extrato
from a1ferramentas_a1tip import soma_tip, imprimir_tip
from a1ferramentas_a1listas import gerar_lista
from a1ferramentas_a1pro import soma_cabos, gerar_mat, completa_tip, op_tip
from a1ferramentas_a1book import new_book
from a1ferramentas_a1load import ler, Autoriza
from a1ferramentas_a1mat_sec import soma_mat_sec, imprimir_mat_sec
from a1ferramentas_a1lst_sec import soma_lst_sec, imprimir_lst_sec
from a1ferramentas_a1lst_pri import soma_lst_pri, imprimir_lst_pri
<<<<<<< HEAD
from win32com.shell import shell, shellcon #Para verificar o nome do usuário
from A1_Fluxodoc import A1_FluxoDoc
=======
from a1ferramentas_a1lst_iso import soma_lst_iso, imprimir_lst_iso
from a1ferramentas_a1rev_pdf import compare_path, switch_color
>>>>>>> bf4ce438cae63a3683b9fd10d310ecae4c9d616d
#from a1ferramentas_ToolTip import CreateToolTip #Permite a criação de tooltips sob os botões, eliminando necessidade de textos fixos
#getcwd() -> 'U:\\Programas\\Python\\a1ferramentas'
#askdirectory() -> 'U:/Programas/Python/a1ferramentas'

def a1fer_open():
    startfile(r"P:\APL\SEA\manual a1ferramentas.pptx")    

#A seguinte função pega o nome do usuário e gera o e-mail para posterior uso
def GetUser():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    usuario = user[9:-8]     #+"@a1.ind.br" #Caso o e-mail seja requerido
    return usuario

def a1tip_open():
    """
    Abre a janela do A1Tip.
    """
    def sel_dir():
        nonlocal local
        nonlocal tip
        local = askdirectory()
        tip = None
        if local != "":
            f1_l1.config(text="Pasta: "+local.split("/")[-1])
        else:
            f1_l1.config(text="Selecione a pasta com os típicos.")
    
    def sel_arq():
        nonlocal local_template
        local_template = askopenfilename()
        if local_template != "":
            f1_l2.config(text="Arquivo: "+local_template.split("/")[-1])
        else:
            f1_l2.config(text="Selecione o arquivo de template/revisão.")
    
    def gerar_tip():
        nonlocal tip
        nonlocal local_template
        if tip == None:
            tip = soma_tip(local, label=f1_l3)
        if tip != None:                
            rev = var_rev.get()
            sap = check1.get()
            ref_fab = check2.get()
            printip, pd_wb, local_template = imprimir_tip(local_template, tip, sap, ref_fab, rev) #Gera um workbook e um dataframe.
            if printip != None:
                printip = revisar_excel(printip, pd_wb, "B", None, rev) #Verifica as mudanças no workbook.
                
                if printip:
                    saveas = askdirectory()
                    if saveas != "":
                        printip.save(saveas+f"/rev{rev}_{local_template.split('/')[-1]}")
                        printip.close()
                        messagebox.showinfo("Aviso", "Típico foi criado com sucesso!")
                        startfile(saveas+f"/rev{rev}_{local_template.split('/')[-1]}")
                    return
        
        messagebox.showinfo("Aviso", "Não foi possível criar o típico!")
        return
    
    frame1 = Toplevel()
    frame1.resizable(False,False)
    frame1.title("A1Tip")
    frame1.focus_set()
    frame1.grab_set()
    frame1.iconbitmap(getcwd()+"\icons\A1Tip.ico")
    bg1 = Canvas(frame1, bg="white", width=400, height=125)
    var_rev = IntVar()
    check1 = IntVar()
    check2 = IntVar()
    local = ""
    tip = None
    local_template = ""
    #GUI A1Tip.
    f1_lf1 = LabelFrame(frame1, text="Arquivos")
    f1_lf1.place(width=400,height=60,x=0,y=0)
    f1_b1 = Button(f1_lf1, text="...", command=sel_dir)
    f1_b1.place(width=20, height=20, x=0, y=0)
    f1_l1 = Label(f1_lf1, text="Selecione a pasta com os típicos.", bg="#f58c32", anchor="nw")
    f1_l1.place(width=300, height=20, x=20, y=0)
    f1_b2 = Button(f1_lf1, text="...", command=sel_arq)
    f1_b2.place(width=20, height=20, x=0, y=20)
    f1_l2 = Label(f1_lf1, text="Selecione o arquivo de template/revisão.", bg="#f58c32", anchor="nw")
    f1_l2.place(width=300, height=20, x=20, y=20)
    f1_b3 = Button(f1_lf1, text="Gerar típico", command=gerar_tip)
    f1_b3.place(width=100, height=40, x=295, y=0)
    f1_lf2 = LabelFrame(frame1, text="Opções")
    f1_lf2.place(width=400,height=40,x=0,y=60)
    f1_r1 = Radiobutton(f1_lf2, text="RV0", variable=var_rev, value=0)
    f1_r1.place(width=44,height=20,x=0,y=0)
    f1_r2 = Radiobutton(f1_lf2, text="RV1", variable=var_rev, value=1)
    f1_r2.place(width=44,height=20,x=44,y=0)
    f1_r3 = Radiobutton(f1_lf2, text="RV2", variable=var_rev, value=2)
    f1_r3.place(width=44,height=20,x=88,y=0)
    f1_r4 = Radiobutton(f1_lf2, text="RV3", variable=var_rev, value=3)
    f1_r4.place(width=44,height=20,x=132,y=0)
    f1_r5 = Radiobutton(f1_lf2, text="RV4", variable=var_rev, value=4)
    f1_r5.place(width=44,height=20,x=176,y=0)
    f1_c1 = Checkbutton(f1_lf2, text="SAP", variable=check1, onvalue=True, offvalue=False)
    f1_c1.place(width=44, height=20, x=220, y=0)
    f1_c2 = Checkbutton(f1_lf2, text="REF e FAB", variable=check2, onvalue=True, offvalue=False, anchor="w")
    f1_c2.place(width=132, height=20, x=264, y=0)
    f1_l3 = Label(frame1, bg="#f58c32", anchor="center")
    f1_l3.place(width=40, height=20, x=5, y=105)
    bg1.pack()
    frame1.mainloop()


def a1rev_open():
    """
    Abre a janela do A1Rev.
    """
    def sel_arq1():
        nonlocal arq1
        arq1 = askopenfilename()
        if arq1 != "":
            f2_l1.config(text="Arquivo 1: "+arq1.split("/")[-1])
        else:
            f2_l1.config(text="Selecione o arquivo de revisão anterior.")
    
    
    def sel_arq2():
        nonlocal arq2
        arq2 = askopenfilename()
        if arq2 != "":
            f2_l2.config(text="Arquivo 2: "+arq2.split("/")[-1])
        else:
            f2_l2.config(text="Selecione o arquivo de revisão atual.")
    
    def revisar_doc():
        tipo_lista = sel_lista.get()
        if tipo_lista == "outra":
            pyxl_wb, pd_wb = carregar_excel(arq1, arq2)
        elif tipo_lista == "controladoria":
            pyxl_wb, pd_wb = fc_extrato(arq2)
        if pyxl_wb != None and pd_wb != None:
            pyxl_wb = revisar_excel(pyxl_wb, pd_wb, f2_e1.get(), f2_e2.get(), 2, seq=check1.get(), tipo_lista=tipo_lista)
            if pyxl_wb != None:
                saveas = askdirectory()
                if saveas != "":
                    pyxl_wb.save(saveas+f"/rev_{arq2.split('/')[-1]}")
                    messagebox.showinfo("Aviso", "Arquivo revisado foi criado com sucesso!")
                    startfile(saveas+f"/rev_{arq2.split('/')[-1]}")
                return
        
            messagebox.showinfo("Aviso", "Não foi possível gerar o arquivo revisado!")
            return
    
    frame2 = Toplevel()
    frame2.resizable(False,False)
    frame2.title("A1Rev")
    frame2.focus_set()
    frame2.grab_set()
    frame2.iconbitmap(getcwd()+"\icons\A1Rev.ico")
    bg2 = Canvas(frame2, bg="white", width=400, height=140)
    check1 = IntVar()
    sel_lista = StringVar()
    arq1 = ""
    arq2 = ""
    #GUI A1Rev.
    f2_lf1 = LabelFrame(frame2, text="Arquivos")
    f2_lf1.place(width=400,height=60,x=0,y=0)
    f2_b1 = Button(f2_lf1, text="...", command=sel_arq1)
    f2_b1.place(width=20, height=20, x=0, y=0)
    f2_l1 = Label(f2_lf1, text="Selecione o arquivo de revisão anterior.", bg="#f58c32", anchor="nw")
    f2_l1.place(width=300, height=20, x=20, y=0)
    f2_b2 = Button(f2_lf1, text="...", command=sel_arq2)
    f2_b2.place(width=20, height=20, x=0, y=20)
    f2_l2 = Label(f2_lf1, text="Selecione o arquivo de revisão atual.", bg="#f58c32", anchor="nw")
    f2_l2.place(width=300, height=20, x=20, y=20)
    f2_b3 = Button(f2_lf1, text="Revisar", command=revisar_doc)
    f2_b3.place(width=100, height=40, x=295, y=0)
    f2_lf2 = LabelFrame(frame2, text="Opções")
    f2_lf2.place(width=400,height=80,x=0,y=60)
    f2_l3 = Label(f2_lf2, text="Chave 1", bg="#f58c32")
    f2_l3.place(x=0,y=0)
    f2_e1 = Entry(f2_lf2, width=10)
    f2_e1.place(x=50,y=0)
    f2_l4 = Label(f2_lf2, text="Chave 2", bg="#f58c32")
    f2_l4.place(x=100,y=0)
    f2_e2 = Entry(f2_lf2, width=10)
    f2_e2.place(x=150,y=0)
    f7_c1 = Checkbutton(f2_lf2, text="Abas com nomes diferentes?", variable=check1, onvalue=True, offvalue=False, anchor="w")
    f7_c1.place(height=20, x=200, y=0)
    f3_r1 = Radiobutton(f2_lf2, text="Controladoria", anchor="nw",variable=sel_lista, value="controladoria")
    f3_r1.place(height=20, x=0,y=20)
    f3_r1 = Radiobutton(f2_lf2, text="Outra lista", anchor="nw",variable=sel_lista, value="outra")
    f3_r1.place(height=20, x=100,y=20)
    bg2.pack()
    frame2.mainloop()


def a1list_open():
    """
    Abre a janela do A1Listas.
    """
    def sel_arq1():
        nonlocal arq1
        arq1 = askopenfilename()
        if arq1 != "":
            f3_l1.config(text="Arquivo 1: "+arq1.split("/")[-1])
        else:
            f3_l1.config(text="Selecione o arquivo da lista revisada ou template.")
    
    def sel_arq2():
        nonlocal arq2
        arq2 = askopenfilename()
        if arq2 != "":
            f3_l2.config(text="Arquivo 2: "+arq2.split("/")[-1])
        else:
            f3_l2.config(text="Selecione o arquivo da Query.")
    
    def gerar_doc():
        tipo_lista = sel_lista.get()
        rev = verifica_valor(f3_e1.get(), int)
        if type(rev) != int:
            messagebox.showinfo("Aviso", "Revisão deve ser um valor inteiro!")
            return
        
        pyxl_wb, pd_wb, new_temp = gerar_lista(arq1, arq2, tipo_lista, rev)
        if pyxl_wb != None and pd_wb != None:
            if tipo_lista == "Lista Instrumentos":
                pyxl_wb = revisar_excel(pyxl_wb, pd_wb, "C", "B", rev, new_template=new_temp, linha_inicial=14)
            elif tipo_lista == "Lista de Linhas":
                pyxl_wb = revisar_excel(pyxl_wb, pd_wb, "G", None, rev, new_template=new_temp, linha_inicial=12)
            elif tipo_lista == "Lista Valv. Manuais":
                pyxl_wb = revisar_excel(pyxl_wb, pd_wb, "B", None, rev, new_template=new_temp, linha_inicial=12)
            else:
                messagebox.showinfo("Aviso", "Selecione um tipo de lista!")
            
            if pyxl_wb != None:
                saveas = askdirectory()
                if saveas != "":
                    pyxl_wb.save(saveas+f"/rev{rev}_{arq1.split('/')[-1]}")
                    messagebox.showinfo("Aviso", f"Arquivo de {tipo_lista} rev{rev} foi criado com sucesso!")
                    startfile(saveas+f"/rev{rev}_{arq1.split('/')[-1]}")
                return
            
            messagebox.showinfo("Aviso", "Não foi possível gerar o arquivo revisado!")
            return
    
    frame3 = Toplevel()
    frame3.resizable(False,False)
    frame3.title("A1Listas")
    frame3.focus_set()
    frame3.grab_set()
    frame3.iconbitmap(getcwd()+"\icons\A1Listas.ico")
    bg3 = Canvas(frame3, bg="white", width=400, height=125)
    sel_lista = StringVar()
    arq1 = ""
    arq2 = ""
    #GUI A1Listas.
    f3_lf1 = LabelFrame(frame3, text="Arquivos")
    f3_lf1.place(width=400,height=60,x=0,y=0)
    f3_b1 = Button(f3_lf1, text="...", command=sel_arq1)
    f3_b1.place(width=20, height=20, x=0, y=0)
    f3_l1 = Label(f3_lf1, text="Selecione o arquivo da lista revisada ou template.", bg="#f58c32", anchor="nw")
    f3_l1.place(width=300, height=20, x=20, y=0)
    f3_b2 = Button(f3_lf1, text="...", command=sel_arq2)
    f3_b2.place(width=20, height=20, x=0, y=20)
    f3_l2 = Label(f3_lf1, text="Selecione o arquivo da Query.", bg="#f58c32", anchor="nw")
    f3_l2.place(width=300, height=20, x=20, y=20)
    f3_b3 = Button(f3_lf1, text="Gerar", command=gerar_doc)
    f3_b3.place(width=100, height=40, x=295, y=0)
    f3_lf2 = LabelFrame(frame3, text="Opções")
    f3_lf2.place(width=400,height=60,x=0,y=60)
    f3_l3 = Label(f3_lf2, text="Revisão", bg="#f58c32")
    f3_l3.place(x=0,y=0)
    f3_e1 = Entry(f3_lf2, width=10)
    f3_e1.place(x=45,y=0)
    f3_r0 = Radiobutton(f3_lf2, text="Lista de instrumentos", anchor="nw",variable=sel_lista, value="Lista Instrumentos")
    f3_r0.place(height=20,x=0,y=20)
    f3_r1 = Radiobutton(f3_lf2, text="Lista de linhas", anchor="nw",variable=sel_lista, value="Lista de Linhas")
    f3_r1.place(height=20,x=135,y=20)
    f3_r2 = Radiobutton(f3_lf2, text="Lista de válvulas manuais", anchor="nw",variable=sel_lista, value="Lista Valv. Manuais")
    f3_r2.place(height=20,x=235,y=20)
    bg3.pack()
    frame3.mainloop()


def a1pro_open():
    """
    Abre a janela do A1Pro.
    """
    def sel_arq1():
        nonlocal arq1
        arq1 = askopenfilename()
        if arq1 != "":
            f4_l1.config(text="Arquivo 1: "+arq1.split("/")[-1])
        else:
            f4_l1.config(text="Selecione um arquivo para template.")
    
    arq2 = ""
    def sel_arq2():
        nonlocal arq2
        nonlocal cabos_somados
        arq2 = askopenfilename()
        cabos_somados = None
        if arq2 != "":
            f4_l2.config(text="Arquivo 2: "+arq2.split("/")[-1])
        else:
            f4_l2.config(text="Selecione um arquivo de relatório de cabos")
    
    def completa_letra(tag):
        nonlocal opcoes_tip
        try:
            ind = list(opcoes_tip["TAG"]).index(tag)
        except:
            messagebox.showinfo("Aviso", "Adicione um condulete selecionando uma opção e inserindo um valor!")
            return
                        
        tam = len(opcoes_tip["CODA1"].item(ind))
        if tag == "ELET":
            #Eletroduto.
            button = f4_b4
            t_min, t_max = 3, 8 
            tipo, coef = var1.get(), var2.get()
            erro1, erro2 = "Selecione uma opção de rosca para eletroduto!", "Selecione um comprimento válido para eletroduto!"
        elif tag == "ABRA":
            #Abraçadeira.
            button = f4_b7
            t_min, t_max = 4, 8 
            tipo, coef = var4.get(), f4_e3.get()
            erro1, erro2 = "Selecione o uso de abraçadeira!", "Insira um comprimento entre suportes válido para Abraçadeira!"
        elif tag == "PRFL":
            #Perfil L.
            button = f4_b8
            t_min, t_max = 3, 11
            tipo, coef = "-", f4_e5.get()
            erro1, erro2 = "Erro ao criar Perfil L!", "Insira um fator de comprimento válido para Perfil L!"
        elif tag == "LUVA":
            #Luva.
            button = f4_b9
            t_min, t_max = 3, 8
            tipo, coef = "-", f4_e7.get()
            erro1, erro2 = "Erro ao criar Luva!", "Insira um coeficiente válido para Luva!"
        elif tag == "COND":
            #Condulete.
            button = f4_b5
            t_min, t_max = 4, 6
            tipo, coef = opcoes_tip["Opção"].item(ind), opcoes_tip["Valor"].item(ind)
            erro1, erro2 = "Erro ao criar Condulete!", "Adicione um novo Condulete!"
    
        coef = verifica_valor(coef, float)
        if tipo:
            if type(coef) == float:
                if tam <= t_max:
                    opcoes_tip = op_tip(array_tip=opcoes_tip, tag_tip=opcoes_tip["TAG"].item(ind), coda1_tip=opcoes_tip["CODA1"].item(ind), 
                                        opcao_tip=tipo, valor_tip=coef) 
                    if f4_lst1.curselection():
                        if f4_lst1.get(f4_lst1.curselection()[0]) == "Voltar" and tam > t_min:
                            opcoes_tip["CODA1"][ind] = opcoes_tip["CODA1"].item(ind)[:-1]
                            tam -= 1
                        elif f4_lst1.get(f4_lst1.curselection()[0]) != "Voltar" and tam < t_max:
                            if f4_lst1.get(f4_lst1.curselection()[0]).split("-")[0] in completa_tip(opcoes_tip["CODA1"].item(ind)):
                                coda1 = opcoes_tip["CODA1"].item(ind) + f4_lst1.get(f4_lst1.curselection()[0]).split("-")[0]
                                opcoes_tip = op_tip(array_tip=opcoes_tip, tag_tip=opcoes_tip["TAG"].item(ind), coda1_tip=coda1, opcao_tip=tipo, valor_tip=coef)
                                tam += 1
                        
                        button.configure(text=opcoes_tip["CODA1"].item(ind))
                    
                    f4_lst1.delete(0,"end")
                    f4_lst1.insert("end","Voltar")
                    if tam < t_max:
                        texto = completa_tip(opcoes_tip["CODA1"].item(ind))
                        for linha in texto:
                            f4_lst1.insert("end", linha+"- "+texto[linha])
            else:
                messagebox.showinfo("Aviso", erro2)
        else:
            messagebox.showinfo("Aviso", erro1)

    def completa_elet():
        completa_letra("ELET")
    
    def completa_abra():
        completa_letra("ABRA")
    
    def completa_prfl():
        completa_letra("PRFL")

    def completa_luva():
        completa_letra("LUVA")
    
    def completa_cond():
        completa_letra("COND")
    
    def gerar_doc():
        nonlocal cabos_somados
        nonlocal arq1
        for i in range(len(opcoes_tip)):
            if opcoes_tip["Valor"].item(i) != 0:
                if opcoes_tip["TAG"].item(i) == "ELET" and len(opcoes_tip["CODA1"].item(i)) == 8:
                    completa_letra("ELET")
                elif opcoes_tip["TAG"].item(i) == "COND" and len(opcoes_tip["CODA1"].item(i)) == 6:
                    completa_letra("COND")
                elif opcoes_tip["TAG"].item(i) == "LUVA" and len(opcoes_tip["CODA1"].item(i)) == 8:
                    completa_letra("LUVA")
                elif opcoes_tip["TAG"].item(i) == "ABRA" and len(opcoes_tip["CODA1"].item(i)) == 8:
                    completa_letra("ABRA")
                elif opcoes_tip["TAG"].item(i) == "PRFL" and len(opcoes_tip["CODA1"].item(i)) == 11:
                    completa_letra("PRFL")
        
        if cabos_somados == None:
            cabos_somados = soma_cabos(arq2)
        if cabos_somados != None:
            wb, arq1 = gerar_mat(cabos_somados, opcoes_tip, arq1)
            if wb != None:
                saveas = askdirectory()
                if saveas != "":
                    wb.save(saveas+f"/mat_{arq1.split('/')[-1]}")
                    messagebox.showinfo("Aviso", "Arquivo de materiais planta foi criado com sucesso!")
                    startfile(saveas+f"/mat_{arq1.split('/')[-1]}")
                return
            
            messagebox.showinfo("Aviso", "Não foi possível gerar o arquivo de materiais_planta!")
            return

    def sel_coef():
        tipo = str(var3.get())
        if tipo in opcoes_tip["Opção"]:
            pos = list(opcoes_tip["Opção"]).index(tipo)
            coef = str(round(opcoes_tip["Valor"].item(pos),2))
            f4_l6.configure(text="Coef "+tipo+" : "+coef)
        else:
            f4_l6.configure(text="Coef "+tipo+" : ")      
    
    def val_coef():
        nonlocal opcoes_tip
        tipo = var3.get()
        coef = f4_e1.get()
        if "COND" in opcoes_tip["TAG"]:
            pos = list(opcoes_tip["TAG"]).index("COND")
            coda1 = opcoes_tip["CODA1"].item(pos)
        else:
            coda1 = "JECO"
        opcoes_tip = op_tip(array_tip=opcoes_tip, tag_tip="COND", coda1_tip=coda1, opcao_tip=tipo, valor_tip=coef)
        f4_l6.configure(text="Coef "+tipo+" : "+coef)
        if "COND" not in opcoes_tip["TAG"]:
            f4_b5.configure(text="JECO")    
    #GUI A1Pro.
    frame4 = Toplevel()
    frame4.resizable(False,False)
    frame4.title("A1Pro")
    frame4.focus_set()
    frame4.grab_set()
    frame4.iconbitmap(getcwd()+"\icons\A1Pro.ico")
    bg4 = Canvas(frame4, bg="white", width=400, height=550)
    var1 = StringVar()
    var2 = StringVar()
    var3 = StringVar()
    var4 = StringVar()
    opcoes_tip = op_tip()
    cabos_somados = None
    arq1 = ""
    f4_lf1 = LabelFrame(frame4, text="Arquivos")
    f4_lf1.place(width=400,height=60,x=0,y=0)
    f4_b1 = Button(f4_lf1, text="...", command=sel_arq1)
    f4_b1.place(width=20, height=20, x=0, y=0)
    f4_l1 = Label(f4_lf1, text="Selecione um arquivo para template.", bg="#f58c32", anchor="nw")
    f4_l1.place(width=300, height=20, x=20, y=0)
    f4_b2 = Button(f4_lf1, text="...", command=sel_arq2)
    f4_b2.place(width=20, height=20, x=0, y=20)
    f4_l2 = Label(f4_lf1, text="Selecione um arquivo de relatório de cabos", bg="#f58c32", anchor="nw")
    f4_l2.place(width=300, height=20, x=20, y=20)
    f4_b3 = Button(f4_lf1, text="Gerar", command=gerar_doc)
    f4_b3.place(width=100, height=40, x=295, y=0)
    f4_lf2 = LabelFrame(frame4, text="Eletroduto")
    f4_lf2.place(width=400,height=65,x=0,y=60)
    f4_l3 = Label(f4_lf2, width=12, text="Código",bg="#f58c32", justify="left")
    f4_l3.place(x=0,y=0)
    f4_r1 = Radiobutton(f4_lf2, text="BSP", variable=var1, value="B", anchor="w")
    f4_r1.place(width=45,height=20,x=200,y=0)
    f4_r2 = Radiobutton(f4_lf2, text="NPT", variable=var1, value="N", anchor="w")
    f4_r2.place(width=45,height=20,x=250,y=0)
    f4_r3 = Radiobutton(f4_lf2, text="Sem Rosca", variable=var1, value="S", anchor="w")
    f4_r3.place(width=85,height=20,x=300,y=0)
    f4_l4 = Label(f4_lf2, width=12, text="Comprimento",bg="#f58c32", justify="left",anchor="nw")
    f4_l4.place(x=0,y=20)
    f4_r4 = Radiobutton(f4_lf2, text="3m", variable=var2, value="3")
    f4_r4.place(width=40,height=20,x=98,y=25)
    f4_r5 = Radiobutton(f4_lf2, text="6m", variable=var2, value="6")
    f4_r5.place(width=40,height=20,x=148,y=25)
    f4_b4 = Button(f4_lf2, width=11, text="JEE", anchor="w", bg="#f58c32", command=completa_elet)
    f4_b4.place(x=100,y=0)
    f4_lf4 = LabelFrame(frame4, text="Condulete")
    f4_lf4.place(width=400,height=95,x=0,y=125)
    f4_l5 = Label(f4_lf4, width=13, text="Código",bg="#f58c32", justify="left")
    f4_l5.place(x=0,y=0)
    f4_r6 = Radiobutton(f4_lf4, text="C0", variable=var3, value="C0", command=sel_coef, anchor="w")
    f4_r6.place(width=40,height=20,x=0,y=25)
    f4_r7 = Radiobutton(f4_lf4, text="LR", variable=var3, value="LR", command=sel_coef, anchor="w")
    f4_r7.place(width=40,height=20,x=40,y=25)
    f4_r8 =Radiobutton(f4_lf4, text="LB", variable=var3, value="LB", command=sel_coef, anchor="w")
    f4_r8.place(width=40,height=20,x=80,y=25)
    f4_r9 = Radiobutton(f4_lf4, text="LL", variable=var3, value="LL", command=sel_coef, anchor="w")
    f4_r9.place(width=40,height=20,x=120,y=25)
    f4_r10 = Radiobutton(f4_lf4, text="X0", variable=var3, value="X0", command=sel_coef, anchor="w")
    f4_r10.place(width=40,height=20,x=160,y=25)
    f4_r11 = Radiobutton(f4_lf4, text="B0", variable=var3, value="B0", command=sel_coef, anchor="w")
    f4_r11.place(width=40,height=20,x=200,y=25)
    f4_r12 = Radiobutton(f4_lf4, text="E0", variable=var3, value="E0", command=sel_coef, anchor="w")
    f4_r12.place(width=40,height=20,x=240,y=25)
    f4_r13 = Radiobutton(f4_lf4, text="T0", variable=var3, value="T0", command=sel_coef, anchor="w")
    f4_r13.place(width=40,height=20,x=280,y=25)
    f4_r14 = Radiobutton(f4_lf4, text="TB", variable=var3, value="TB", command=sel_coef, anchor="w")
    f4_r14.place(width=40,height=20,x=320,y=25)
    f4_b6 = Button(f4_lf4, width=9, height=1, text="Inserir:",bg="#f58c32",anchor="nw", command=val_coef)
    f4_b6.place(x=0,y=45)
    f4_e1 = Entry(f4_lf4, width=5)
    f4_e1.place(x=75,y=45)
    f4_l6 = Label(f4_lf4, width=15, height=1, text="Coef  :",bg="#f58c32",anchor="nw")
    f4_l6.place(x=110,y=45)
    f4_b5 = Button(f4_lf4, width=11, text="JECO", anchor="w", bg="#f58c32", command=completa_cond)
    f4_b5.place(x=100,y=0)
    f4_lf5 = LabelFrame(frame4, text="Abraçadeira")
    f4_lf5.place(width=400,height=75,x=0,y=220)
    f4_l7 = Label(f4_lf5, width=21, text="Código",bg="#f58c32", justify="left",anchor="nw")
    f4_l7.place(x=52,y=0)
    f4_l8 = Label(f4_lf5, width=21, text="Distância entre Suportes(m)",bg="#f58c32", justify="left",anchor="nw")
    f4_l8.place(x=52,y=25)
    f4_e3 = Entry(f4_lf5, width=15)
    f4_e3.place(x=205,y=25)
    f4_r15 = Radiobutton(f4_lf5, text="SIM", variable=var4, value="S", anchor="w")
    f4_r15.place(width=50,height=20,x=0,y=0)
    f4_r16 = Radiobutton(f4_lf5, text="NÃO", variable=var4, value="N", anchor="w")
    f4_r16.place(width=50,height=20,x=0,y=20)
    f4_b7 = Button(f4_lf5, width=11, text="JEAB", anchor="w", bg="#f58c32", command=completa_abra)
    f4_b7.place(x=205,y=0)
    f4_lf6 = LabelFrame(frame4, text="Perfil L")
    f4_lf6.place(width=400,height=50,x=0,y=295)
    f4_l9 = Label(f4_lf6, width=6, text="Código",bg="#f58c32", justify="left",anchor="nw")
    f4_l9.place(x=0,y=0)
    f4_l10 = Label(f4_lf6, width=15, text="Fator de comp(m)",bg="#f58c32", justify="left",anchor="nw")
    f4_l10.place(x=145,y=0)
    f4_e5 = Entry(f4_lf6, width=10)
    f4_e5.place(x=260,y=0)
    f4_b8 = Button(f4_lf6, width=11, text="MPE", anchor="w", bg="#f58c32", command=completa_prfl)
    f4_b8.place(x=50,y=0)
    f4_lf7 = LabelFrame(frame4, text="Luva")
    f4_lf7.place(width=400,height=50,x=0,y=345)
    f4_l11 = Label(f4_lf7, width=6, text="Código",bg="#f58c32", justify="left",anchor="nw")
    f4_l11.place(x=0,y=0)
    f4_l12 = Label(f4_lf7, width=6, text="Coef(%)",bg="#f58c32", justify="left",anchor="nw")
    f4_l12.place(x=145,y=0)
    f4_e7 = Entry(f4_lf7, width=5)
    f4_e7.place(x=195,y=0)
    f4_b9 = Button(f4_lf7, width=11, text="JEL", anchor="w", bg="#f58c32", command=completa_luva)
    f4_b9.place(x=50,y=0)
    f4_lf8 = LabelFrame(frame4, text="Códigos")
    f4_lf8.place(width=400,height=160,x=0,y=395)
    f4_sby1 = Scrollbar(f4_lf8)
    f4_sby1.place(width=25, height=140, x=365, y=0)
    f4_sbx1 = Scrollbar(f4_lf8, orient="horizontal")
    f4_sbx1.place(width=365, height=25, x=0, y=115)
    f4_lst1 = Listbox(f4_lf8, yscrollcommand = f4_sby1.set, xscrollcommand = f4_sbx1.set)
    f4_lst1.place(width=365, height=115, x=0, y=0)
    f4_sby1.config(command = f4_lst1.yview)
    f4_sbx1.config(command = f4_lst1.xview)
    bg4.pack()
    frame4.mainloop()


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
    frame5.iconbitmap(getcwd()+"\icons\A1Ferramentas.ico")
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

def a1mat_listas_open():
    """
    Abre a janela do A1MatListas.
    """
    def sel_dir():
        nonlocal local
        if sel_lista.get() == "lst_iso":
            local = askopenfilename()
        else:
            local = askdirectory()
        if local != "":
            f6_l1.config(text="Pasta: "+local.split("/")[-1])
        else:
            f6_l1.config(text="Selecione a pasta com os materiais.")
    
    def sel_arq():
        nonlocal local_template
        local_template = askopenfilename()
        if local_template != "":
            f6_l2.config(text="Arquivo: "+local_template.split("/")[-1])
        else:
            f6_l2.config(text="Selecione o arquivo de template/revisão.")
    #Gera típico.
    
    def verifica_tip():
        try:
            sel_lista.get()
        except:
            messagebox.showinfo("Aviso", "Selecione um tipo de lista!")
            frame6.focus()
            return False
        if sel_lista.get() == "lst_sec" or sel_lista.get() == "lst_pri" or sel_lista.get() == "mat_sec":
            return True
        else:
            return False
        print(sel_lista.get())
    def gerar_tip():
<<<<<<< HEAD
        
        if verifica_tip():
            nonlocal local_template
            tipo_lista = sel_lista.get()
            if tipo_lista == "mat_sec":
                func1, func2, key1, key2, dict_keys = soma_mat_sec, imprimir_mat_sec, "A", "B", {"Relatório Geral":[1,1], "Anexo I Relat Revisões":[1,1], "Anexo II Relat Total Suporte":[1,2],
                                                                                                 "General Report":[1,1],"Revision Report":[1,1],"Total List Report":[1,2]}
            elif tipo_lista == "lst_sec":
                func1, func2, key1, key2, dict_keys = soma_lst_sec, imprimir_lst_sec, "A", None, None
            elif tipo_lista == "lst_pri":
                func1, func2, key1, key2, dict_keys = soma_lst_pri, imprimir_lst_pri, None, None, None
            
            tip, tip2 = func1(local, label=f6_l3, eng=trans_str.get())
            if not tip.empty:                
                rev = verifica_valor(f6_cb.get(), int)
                if type(rev) == int:
                    printip, pd_wb = func2(local_template, tip, rev, label=f6_l3, df2=tip2) #Gera um workbook e um dataframe.
                    if printip != None:
                        if key1:
                            printip = revisar_excel(printip, pd_wb, key1, key2, rev, dict_keys=dict_keys, linha_inicial=12) #Verifica as mudanças no workbook.
                        saveas = askdirectory()
                        if saveas != "":
                            printip.save(saveas+f"/rev{rev}_{local_template.split('/')[-1]}")
                            printip.close()
                            messagebox.showinfo("Aviso", "Lista foi criada com sucesso!")
                            startfile(saveas+f"/rev{rev}_{local_template.split('/')[-1]}")
                        return
                else:
                    messagebox.showinfo("Aviso", "Revisão deve ser um valor inteiro!")
=======
        nonlocal local_template
        tipo_lista = sel_lista.get()
        if tipo_lista == "mat_sec":
            func1, func2, key1, key2, dict_keys = soma_mat_sec, imprimir_mat_sec, "A", "B", {"Relatório Geral":[1,1], "Anexo I Relat Revisões":[1,1], "Anexo II Relat Total Suporte":[1,2],
                                                                                             "General Report":[1,1],"Revision Report":[1,1],"Total List Report":[1,2]}
        elif tipo_lista == "lst_sec":
            func1, func2, key1, key2, dict_keys = soma_lst_sec, imprimir_lst_sec, "A", None, None
        elif tipo_lista == "lst_pri":
            func1, func2, key1, key2, dict_keys = soma_lst_pri, imprimir_lst_pri, None, None, None
        elif tipo_lista == "lst_iso":
            func1, func2, key1, key2, dict_keys = soma_lst_iso, imprimir_lst_iso, "A", None, {"Relatório Geral":[1,2], "Anexo II Relat Total Linha":[1,1], "Anexo III Lista Iso":[2,2]}
        
        tip, tip2 = func1(local, label=f6_l3, eng=trans_str.get())
        if not tip.empty:                
            rev = verifica_valor(f6_e1.get(), int)
            if type(rev) == int:
                printip, pd_wb = func2(local_template, tip, rev, label=f6_l3, df2=tip2, eng=trans_str.get()) #Gera um workbook e um dataframe.
                if printip != None:
                    if key1:
                        printip = revisar_excel(printip, pd_wb, key1, key2, rev, dict_keys=dict_keys, linha_inicial=12, ignore_title=["CAPA", "Anexo II Relat Total Linha", "Anexo III Lista Iso"]) #Verifica as mudanças no workbook.
                    saveas = askdirectory()
                    if saveas != "":
                        printip.save(saveas+f"/rev{rev}_{local_template.split('/')[-1]}")
                        printip.close()
                        messagebox.showinfo("Aviso", "Lista foi criada com sucesso!")
                        startfile(saveas+f"/rev{rev}_{local_template.split('/')[-1]}")
>>>>>>> bf4ce438cae63a3683b9fd10d310ecae4c9d616d
                    return
            
            messagebox.showinfo("Aviso", "Não foi possível criar a lista de materiais!")
            return
    
    #GUI A1MatListas.
    local = ""
    local_template = ""
    sel_lista = StringVar()
    trans_str = IntVar()
    frame6 = Toplevel()
    frame6.resizable(False,False)
    frame6.title("A1MatListas")
    frame6.focus_set()
    frame6.grab_set()
    frame6.iconbitmap(getcwd()+"\icons\A1Ferramentas.ico")
    bg6 = Canvas(frame6, bg="white", width=400, height=210)
    f6_lf1 = LabelFrame(frame6, text="Arquivos")
    f6_lf1.place(width=400,height=60,x=0,y=0)
    f6_b1 = Button(f6_lf1, text="...", command=sel_dir)
    f6_b1.place(width=20, height=20, x=0, y=0)
    f6_l1 = Label(f6_lf1, text="Selecione a pasta com os materiais.", bg="#f58c32", anchor="nw")
    f6_l1.place(width=300, height=20, x=20, y=0)
    f6_b2 = Button(f6_lf1, text="...", command=sel_arq)
    f6_b2.place(width=20, height=20, x=0, y=20)
    f6_l2 = Label(f6_lf1, text="Selecione o arquivo de template/revisão.", bg="#f58c32", anchor="nw")
    f6_l2.place(width=300, height=20, x=20, y=20)
    f6_b3 = Button(f6_lf1, text="Gerar lista", command=gerar_tip)
    f6_b3.place(width=100, height=40, x=295, y=0)
    f6_lf2 = LabelFrame(frame6, text="Opções")
    f6_lf2.place(width=400,height=150,x=0,y=60)
    f6_l3 = Label(f6_lf2, text="Selecione a revisão", bg="#f58c32")
    f6_l3.place(x=190, y=0)
    f6_cb = ttk.Combobox(f6_lf2,values = [0,1,2,3,4,5,6,7,8,9,10],width=10)
    f6_cb.place(x=305, y=0)
    f6_c1 = Checkbutton(f6_lf2, text="Mat Sec in English", variable=trans_str, onvalue=True, offvalue=False)
<<<<<<< HEAD
    f6_c1.place(x=5, y=60)
    f6_r1 = Radiobutton(f6_lf2, text="Materiais Sec", variable=sel_lista, value="mat_sec")
    f6_r1.place(x=5, y=0)
    f6_r1.option_clear()
    f6_r2 = Radiobutton(f6_lf2, text="Lista Sec", variable=sel_lista, value="lst_sec")
    f6_r2.place(x=5, y=20)
    f6_r2.option_clear()
    f6_r3 = Radiobutton(f6_lf2, text="Lista Pri", variable=sel_lista, value="lst_pri")
    f6_r3.place(x=5, y=40)
    f6_r3.option_clear()
    f6_l3 = Label(frame6, bg="#f58c32", anchor="center")
    f6_l3.place(width=40, height=40, x=5, y=170)
=======
    f6_c1.place(x=0, y=20)
    f6_r1 = Radiobutton(f6_lf2, text="Materiais Secundários", variable=sel_lista, value="mat_sec")
    f6_r1.place(x=100, y=0)
    f6_r2 = Radiobutton(f6_lf2, text="Lista Secundários", variable=sel_lista, value="lst_sec")
    f6_r2.place(x=200, y=0)
    f6_r3 = Radiobutton(f6_lf2, text="Lista Primários", variable=sel_lista, value="lst_pri")
    f6_r3.place(x=100, y=20)
    f6_r3 = Radiobutton(f6_lf2, text="Lista Isolamento", variable=sel_lista, value="lst_iso")
    f6_r3.place(x=200, y=20)
    f6_l3 = Label(frame6, bg="orange", anchor="center")
    f6_l3.place(width=40, height=40, x=5, y=130)
>>>>>>> bf4ce438cae63a3683b9fd10d310ecae4c9d616d
    bg6.pack()
    frame6.mainloop()

def a1_load_open():

    if Autoriza():
        def read():
                Moz = check1.get()
                Chr = check2.get()
                Edge = check3.get()
                ler(Moz,Chr,Edge)
        def abrir_padrão():
            try:
                startfile("P:/PRJ/OS/CC 060-314 Padrões_de_Suporte_de_Tubulação/05_Mecanica/01_CADERNO DE SUPORTE PADRÃO/DC POR SUPORTE.xlsx")
            except:
                messagebox.showinfo("Aviso", "Você não tem acesso ao arquivo padrão pela rede, contate o setor de suportação")
                
        frame7 = Toplevel()
        frame7.resizable(False,False)
        frame7.title("A1_LOAD")
        frame7.iconbitmap(getcwd()+"\icons\A1ferramentas.ico")
        f7_bg = Canvas(frame7, bg="white", width=200, height=250)
        f7_lf1 = LabelFrame(frame7)
        f7_lf1.place(width=200,height=250,x=0,y=0)
        f7_b1 = Button(f7_lf1, text="LOAD", command=read, bg="#f58c32")
        f7_b1.place(width=100, height=70, x=90, y=175)
        # Variáveis dos CheckButtons
        check1 = IntVar()
        check2 = IntVar()
        check3 = IntVar()
        f7_c1 = Checkbutton(f7_lf1, text="Mozilla", variable=check1, onvalue=True, offvalue=False)
        f7_c1.place(width=70, height=20, x=4, y=180)
        f7_c2 = Checkbutton(f7_lf1, text="Chrome", variable=check2, onvalue=True, offvalue=False, anchor="w")
        f7_c2.place(width=70, height=20, x=6, y=200)
        f7_c2 = Checkbutton(f7_lf1, text="Explorer", variable=check3, onvalue=True, offvalue=False, anchor="w")
        f7_c2.place(width=70, height=20, x=6, y=220)
        #Selecione um arquivo Excel na extenção .XLSX após pressionar o botão abaixo e então basta realizar o login do greendocs que o seu download será iniciado!
        f7_l1 = Label(f7_lf1, wraplength=187, text="INSTRUÇÕES: \n1. Selecione o navegador;\n2.Realize o login no Greendocs no navegador escolhido;\n3.Pressione o botão abaixo;"+
                   "\n4.Selecione o arquivo do Excel .XLSX no padrão ->\n5.O download será realizado na pasta padrão do Browser (navegador)",bg="#f58c32", justify="left",anchor="nw")
        f7_b2 = Button(f7_lf1, text="Padrão", command=abrir_padrão, bg="green")
        f7_b2.place(width=50, height=15, x=120, y=99)
        f7_l1.place(x=5,y=5)
        f7_bg.pack()
        frame7.mainloop()
    else:
        messagebox.showinfo("Aviso", "Você não tem autorização para utilizar esse recurso no momento!")

    def read():
            Moz = check1.get()
            Chr = check2.get()
            Edge = check3.get()
            ler(Moz,Chr,Edge)
    def abrir_padrão():
        startfile("P:/PRJ/OS/CC 060-314 Padrões_de_Suporte_de_Tubulação/05_Mecanica/01_CADERNO DE SUPORTE PADRÃO/DC POR SUPORTE.xlsx")
    frame7 = Toplevel()
    frame7.resizable(False,False)
    frame7.title("A1_LOAD")
    frame7.iconbitmap(getcwd()+"\icons\A1ferramentas.ico")
    f7_bg = Canvas(frame7, bg="white", width=200, height=250)
    f7_lf1 = LabelFrame(frame7)
    f7_lf1.place(width=200,height=250,x=0,y=0)
    f7_b1 = Button(f7_lf1, text="LOAD", command=read, bg="#f58c32")
    f7_b1.place(width=100, height=70, x=90, y=175)
    # Variáveis dos CheckButtons
    check1 = IntVar()
    check2 = IntVar()
    check3 = IntVar()
    f7_c1 = Checkbutton(f7_lf1, text="Mozilla", variable=check1, onvalue=True, offvalue=False)
    f7_c1.place(width=70, height=20, x=4, y=180)
    f7_c2 = Checkbutton(f7_lf1, text="Chrome", variable=check2, onvalue=True, offvalue=False, anchor="w")
    f7_c2.place(width=70, height=20, x=6, y=200)
    f7_c2 = Checkbutton(f7_lf1, text="Explorer", variable=check3, onvalue=True, offvalue=False, anchor="w")
    f7_c2.place(width=70, height=20, x=6, y=220)
    #Selecione um arquivo Excel na extenção .XLSX após pressionar o botão abaixo e então basta realizar o login do greendocs que o seu download será iniciado!
    f7_l1 = Label(f7_lf1, wraplength=187, text="INSTRUÇÕES: \n1. Selecione o navegador;\n2.Realize o login no Greendocs no navegador escolhido;\n3.Pressione o botão abaixo;"+
               "\n4.Selecione o arquivo do Excel .XLSX no padrão ->\n5.O download será realizado na pasta padrão do Browser (navegador)",bg="#f58c32", justify="left",anchor="nw")
    f7_b2 = Button(f7_lf1, text="Padrão", command=abrir_padrão, bg="green")
    f7_b2.place(width=50, height=15, x=120, y=99)
    f7_l1.place(x=5,y=5)
    f7_bg.pack()
    frame7.mainloop()

def a1_rev_pdf_open():

    """
    Abre a janela do A1_Fluxodoc.
    """
<<<<<<< HEAD
=======
    def sel_arq1():
        nonlocal arq1
        arq1 = askdirectory()
        if arq1 != "":
            f8_l1.config(text="Diretório 1: "+arq1.split("/")[-1])
        else:
            f8_l1.config(text="Selecione o diretório da revisão anterior.")
    
    def sel_arq2():
        nonlocal arq2
        arq2 = askdirectory()
        if arq2 != "":
            f8_l2.config(text="Diretório 2: "+arq2.split("/")[-1])
        else:
            f8_l2.config(text="Selecione o diretório da revisão atual.")
    
    def revisar_arq():
        def prev_image():
            nonlocal seq_img
            nonlocal pos
            nonlocal RGB, R, G, B
            if pos > 0:
                pos -= 1
            else:
                return
            img = seq_img[pos][0]
            RGB = switch_color(img, "RGB")
            R = switch_color(img, "Old")
            G = switch_color(img, "New")
            B = switch_color(img, "Cmt")
            color_options()
        
        def next_image():
            nonlocal seq_img
            nonlocal pos
            nonlocal RGB, R, G, B
            if pos < len(seq_img)-1:
                pos += 1
            else:
                return
            img = seq_img[pos][0]
            RGB = switch_color(img, "RGB")
            R = switch_color(img, "Old")
            G = switch_color(img, "New")
            B = switch_color(img, "Cmt")
            color_options()
        
        def color_options():
            color = sel.get()
            if color == "New":
                img2 = G
            elif color == "Old":
                img2 = R
            elif color == "Cmt":
                img2 = B
            else:
                img2 = RGB
            img2 = Image.fromarray(img2)
            photo = ImageTk.PhotoImage(img2)
            f8_sub1_l1.config(image=photo)
            f8_sub1_l1.image = photo
            f8_sub1_l1.update()
        
        def motion(event):
            nonlocal RGB, B
            x, y = event.x, event.y
            RGB[y:y+10,x:x+10,2] = 255
            RGB[y:y+10,x:x+10,1] = 0
            RGB[y:y+10,x:x+10,0] = 0
            B[y:y+10,x:x+10,2] = 255
            B[y:y+10,x:x+10,1] = 0
            B[y:y+10,x:x+10,0] = 0
            color_options()
        
        nonlocal arq1
        nonlocal arq2
        seq_img = compare_path(arq1, arq2, label=f8_l3)
        pos = 1
        RGB, R, G, B = 0, 0, 0, 0
        #GUI Revisar Arquivo.
        frame8_sub1 = Toplevel()
        frame8_sub1.resizable(False,False)
        frame8_sub1.title("A1RevPDF")
        frame8_sub1.focus_set()
        frame8_sub1.grab_set()
        f8_sub1_bg = Canvas(frame8_sub1, width=1010, height= 800)
        sel = StringVar()
        f8_sub1_lf1 = LabelFrame(frame8_sub1, text="Select")
        f8_sub1_lf1.place(x=5, y=0, width=1000, height=50)
        f8_sub1_r0 = Radiobutton(f8_sub1_lf1, text="RGB", anchor="nw",variable=sel, value="RGB")
        f8_sub1_r0.place(height=20,x=0,y=0)
        f8_sub1_r1 = Radiobutton(f8_sub1_lf1, text="Inserido", anchor="nw",variable=sel, value="New")
        f8_sub1_r1.place(height=20,x=50,y=0)
        f8_sub1_r2 = Radiobutton(f8_sub1_lf1, text="Removido", anchor="nw",variable=sel, value="Old")
        f8_sub1_r2.place(height=20,x=120,y=0)
        f8_sub1_r3 = Radiobutton(f8_sub1_lf1, text="Comentado", anchor="nw",variable=sel, value="Cmt")
        f8_sub1_r3.place(height=20,x=200,y=0)
        f8_sub1_b0 = Button(f8_sub1_lf1, text="Switch Color", command=color_options)
        f8_sub1_b0.place(width=100, height=25, x=300, y=0)
        f8_sub1_b1 = Button(f8_sub1_lf1, text="Prev", command=prev_image)
        f8_sub1_b1.place(width=50, height=25, x=400, y=0)
        f8_sub1_b2 = Button(f8_sub1_lf1, text="Next", command=next_image)
        f8_sub1_b2.place(width=50, height=25, x=450, y=0)
        f8_sub1_lf2 = LabelFrame(frame8_sub1, text="Image")
        f8_sub1_lf2.place(x=5, y=50, width=1000, height=750)
        f8_sub1_container = ttk.Frame(f8_sub1_lf2)
        f8_sub1_canvas = Canvas(f8_sub1_container, width=1000, height=750)
        f8_sub1_scrollbary = ttk.Scrollbar(f8_sub1_container, orient="vertical", command=f8_sub1_canvas.yview)
        f8_sub1_scrollbarx = ttk.Scrollbar(f8_sub1_container, orient="horizontal", command=f8_sub1_canvas.xview)
        f8_sub1_scrollable_frame = ttk.Frame(f8_sub1_canvas)
        f8_sub1_scrollable_frame.bind(
            "<Configure>",
            lambda e: f8_sub1_canvas.configure(
                scrollregion=f8_sub1_canvas.bbox("all")
            )
        )
        f8_sub1_canvas.create_window((0, 0), window=f8_sub1_scrollable_frame, anchor="nw")
        f8_sub1_canvas.configure(yscrollcommand=f8_sub1_scrollbary.set, xscrollcommand=f8_sub1_scrollbarx.set)
        f8_sub1_l1 = ttk.Label(f8_sub1_scrollable_frame, text="Image")
        f8_sub1_l1.bind("<Button-1>", motion)
        f8_sub1_container.pack()
        f8_sub1_scrollbarx.pack(side="bottom", fill="x")
        f8_sub1_scrollbary.pack(side="right", fill="y")
        f8_sub1_canvas.pack(side="left", fill="both", expand=True)
        f8_sub1_l1.pack(side="left", fill="both")
        f8_sub1_bg.pack()
        prev_image()
        frame8_sub1.mainloop()
        return
>>>>>>> bf4ce438cae63a3683b9fd10d310ecae4c9d616d
    
    A1_FluxoDoc()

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
        lf4.place(width=360,height=50,x=0,y=150) #Posiciona o LabelFrame 3
        lb0 = Label(lf4, wraplength=350, text=self.text, justify='left', 
                       background="#f58c32", relief='solid', borderwidth=1,
                       font=("times", "11", "normal"), fg="#FFFFFF") #Escreve a mensagem explicativa e escreve no label0 desse frame
        lb0.place(width=350, height=40, x = 2.5, y = 2.5) #Posiciona o Frame

    def close(self, event=None):
        lf4 = LabelFrame(root)
        lf4.place(width=360,height=50,x=0,y=150)
        lb0 = Label(lf4, wraplength=350, text="Posicione o cursor sobre um botão para visualizar aqui sua funcionalidade", justify='left',
                    background='#e5e5e5', relief='solid', borderwidth=1,
                    font=("times", "11", "normal"))
        lb0.place(width=350, height=40, x = 2.5, y = 2.5)

Usuario = GetUser()
#GUI Principal.
root = Tk()
root.resizable(False,False)
root.title("A1Ferramentas, Olá "+ Usuario)
root.iconbitmap(getcwd()+"\icons\A1Ferramentas.ico")
w = 360 # Largura da tela da interface
h = 200 # Altura da tela da interface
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
A1Tip = PhotoImage(file = getcwd()+"/Icons/btnA1Tip.png")
A1Rev = PhotoImage(file = getcwd()+"/Icons/btnA1Rev.png")
A1Listas = PhotoImage(file = getcwd()+"/Icons/btnA1Listas.png")
A1Pro = PhotoImage(file = getcwd()+"/Icons/btnA1Pro.png")
A1Book = PhotoImage(file = getcwd()+"/Icons/btnA1Book.png")
A1MatListas = PhotoImage(file = getcwd()+"/Icons/btnA1MatListas.png")
A1Load = PhotoImage(file = getcwd()+"/Icons/btnA1Load.png")
A1RevPdf = PhotoImage(file = getcwd()+"/Icons/btnA1RevPdf.png")
A1Manual = PhotoImage(file = getcwd()+"/Icons/btnA1Manual.png")

lf1 = LabelFrame(root)
lf1.place(width=360,height=150,x=0,y=0)
b1 = Button(lf1)
b1.config(image=A1Tip, command=a1tip_open, width="100", height="40", bd=0)
b1.place(x=7, y=1.5)
button1_ttp = Explica(b1, "Soma típicos de vários arquivos e gera uma lista de materiais separados por família.")
b2 = Button(lf1)
b2.config(image=A1Rev, command=a1rev_open, width="100", height="40", bd=0)
b2.place(x=128.5, y=1.5)
button2_ttp = Explica(b2, "Revisa as alterações entre dois arquivos com o mesmo template  e faz uma marcação nas mudanças.")
b3 = Button(lf1)
b3.config(image=A1Listas, command=a1list_open, width="100", height="40", bd=0)
b3.place(x=250, y=1.5)
button3_ttp = Explica(b3, "Gera as listas de instrumentos, linhas e válvulas manuais.")

b4 = Button(lf1)
b4.config(image=A1Pro, command=a1pro_open, width="100", height="40", bd=0)
b4.place(x=7, y=51.5)
button4_ttp = Explica(b4, "Gera a lista de materias da planta utilizando o relatório de cabos do A1Cabos.")
b5 = Button(lf1)
b5.config(image=A1Book, command=a1book_open, width="100", height="40", bd=0)
b5.place(x=128.5, y=51.5)
button5_ttp = Explica(b5, "Agrupa as planilhas de vários arquivos do excel em um único arquivo.")
b6 = Button(lf1)
b6.config(image=A1MatListas, command=a1mat_listas_open, width="100", height="40", bd=0)
b6.place(x=250, y=51.5)
button6_ttp = Explica(b6, "Gera as listas de materiais de secundários e lista de secundários.")

b7 = Button(lf1)
b7.config(image=A1Load, command=a1_load_open, width="100", height="40", bd=0)
b7.place(x=7, y=101.5)
button7_ttp = Explica(b7, "Realiza download automático de documentos do Greendocs provenientes de uma pasta do Excel.")
b8 = Button(lf1)
b8.config(image=A1RevPdf, command=a1_rev_pdf_open, width="100", height="40", bd=0)
b8.place(width=100, height=40, x=128.5, y=101.5)
button8_ttp = Explica(b8, "Realiza a revisão entre dois arquivos com formato .pdf.")
b0 = Button(lf1)
b0.config(image=A1Manual, command=a1fer_open, width="100", height="40", bd=0)
b0.place(x=250, y=101.5)
button0_ttp = Explica(b0, "Abre o manual do a1ferramentas.")

lf4 = LabelFrame(root)
lf4.place(width=360,height=50,x=0,y=150)
lb0 = Label(lf4, wraplength=350, text="Selecione um botão para visualizar aqui sua funcionalidade", justify='left',
                       background='#e5e5e5', relief='solid', borderwidth=1,
                       font=("times", "11", "normal"))
lb0.place(width=350, height=40, x = 2.5, y = 2.5)
bg.pack()
root.mainloop()