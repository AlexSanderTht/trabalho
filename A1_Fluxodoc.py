# -*- coding: utf-8 -*-
"""
Created on Mon Dec  9 11:10:25 2019

@author: marcelo.filho
"""

from tkinter import Label, Button, ttk, LabelFrame, PhotoImage, Canvas, Toplevel, messagebox
from os import getcwd, makedirs
from pyodbc import connect
from win32com.shell import shell, shellcon #Para verificar o nome do usuário

def A1_FluxoDoc():
    
    #A seguinte função pega o nome do usuário e gera o e-mail para posterior uso
    def GetUser():
        user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
        usuario = user[9:-8]     #+"@a1.ind.br" #Caso o e-mail seja requerido
        return usuario
    
    def add_doc():
        
        if verifica_Cad():
            Os = cb1.get()
            Subarea = cb2.get()
            Documento = cb3.get()
            Rev = cb4.get()
            if Os != "":
                cursor.execute("select * from tb_doc_area where tb_doc_area_os=?",Os)
                if not cursor.fetchone():
                    cursor.execute(f"insert into tb_doc_area(tb_doc_area_os) values ('{Os}')")
                    con.commit()
            if Subarea != "":
                cursor.execute("select * from tb_doc_subareas where tb_doc_subareas_desc=?",Subarea)
                if not cursor.fetchone():
                    cursor.execute(f"insert into tb_doc_subareas(tb_doc_subareas_desc) values ('{Subarea}')")
                    con.commit()
            if Documento != "":
                cursor.execute("select * from tb_doc_documentos where tb_doc_documentos_nome=?",Documento)
                if not cursor.fetchone():
                    cursor.execute(f"insert into tb_doc_documentos(tb_doc_documentos_nome) values ('{Documento}')")
                    con.commit()
            if Rev != "":
                cursor.execute("select * from tb_doc_rev where tb_doc_rev_rev=?",Rev)
                if not cursor.fetchone():
                    cursor.execute(f"insert into tb_doc_rev(tb_doc_rev_rev) values ('{Rev}')")
                    con.commit()
            Atualiza_cmb()
        
    def A1_Rev_PDF():
        if verifica_Cons(str(cb1.get()), 'Os'):
            if verifica_Cons(str(cb2.get()), 'Sub-Área'):
                if verifica_Cons(str(cb3.get()), 'Documento'):
                    if verifica_Cons(str(cb4.get()), 'Revisão'):
                        print("Chamar tela do A1 rev image")
                    else:
                        print("Num sei, to loko")
            
    def verifica_Cad():
        try:
            str(cb1.get())
            str(cb2.get())
            str(cb3.get())
            str(cb4.get())
        except:
            messagebox.showinfo("Aviso","Informe corretamente todos os parâmetros")
            frame1.focus()
            return False
    
        if str(cb1.get()) == "":
            messagebox.showinfo("Aviso","Informe a Os a ser pesquisada")
            frame1.focus()
            return False
            if str(cb2.get()) == "":
                messagebox.showinfo("Aviso","Informe corretamente todos os parâmetros")
                frame1.focus()
                return False
                if str(cb3.get()) == "": 
                    messagebox.showinfo("Aviso","Informe corretamente todos os parâmetros")
                    frame1.focus()
                    return False
                    if str(cb4.get()) == "":
                        messagebox.showinfo("Aviso","Informe corretamente todos os parâmetros")
                        frame1.focus()
                        return False
                    else:
                        return True
            
    def verifica_Cons(s,cmb):
        cursor.execute("select tb_doc_area_os from tb_doc_area where tb_doc_area_os like '"+s+"%'")
        Cons = [x[0] for x in cursor.fetchall()]
        if Cons != "" and len(Cons) > 0:
            return True
        else:
            messagebox.showinfo("Aviso","O Parâmetro "+ cmb + " não está cadastrado! Utilize o campo de pesquisa ou cadastre o documento")
            frame1.focus()
            return False
        
    def Atualiza():
        nonlocal Cursor_Os, Cursor_Sub, Cursor_Doc, Cursor_Rev, cursor, con
        
        cursor.execute("select tb_doc_area_os from tb_doc_area") #Recebe as OS cadastradas
        Cursor_Os = [x[0] for x in cursor.fetchall()]
        cursor.execute("select tb_doc_subareas_desc from tb_doc_subareas") #Recebe as Sub-áreas cadastradas
        Cursor_Sub = [x[0] for x in cursor.fetchall()]
        cursor.execute("select tb_doc_documentos_nome from tb_doc_documentos") #Recebe os Documentos cadastrados
        Cursor_Doc = [x[0] for x in cursor.fetchall()]
        cursor.execute("select tb_doc_rev_rev from tb_doc_rev") #Recebe as Revisões cadastradas
        Cursor_Rev = [x[0] for x in cursor.fetchall()]
    
    def Atualiza_cmb():
        nonlocal Cursor_Os, Cursor_Sub, Cursor_Doc, Cursor_Rev
        Atualiza()
        cb1.config(value=Cursor_Os)
        cb2.config(value=Cursor_Sub)
        cb3.config(value=Cursor_Doc)
        cb4.config(value=Cursor_Rev)
    
    def on_keyrelease1(event):
        cursor.execute("select tb_doc_area_os from tb_doc_area where tb_doc_area_os like '"+str(event.widget.get())+"%'")
        pesquisa = [x[0] for x in cursor.fetchall()]
        cb1.config(value=pesquisa)
    
    def on_keyrelease2(event):
        cursor.execute("select tb_doc_area_os from tb_doc_area where tb_doc_area_os like '"+str(event.widget.get())+"%'")
        pesquisa = [x[0] for x in cursor.fetchall()]
        cb3.config(value=pesquisa)
    
    def create(path):
        nonlocal existe
        try:
            makedirs(path)
        except FileExistsError:
            existe = True
        pass
    
    try:
        con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=root;PASSWORD=lembrei")
        cursor = con.cursor()
    except:
        messagebox("Erro","Não há conexão com o banco de dados")
        exit
        
    existe = False
    Cursor_Os = []
    Cursor_Sub = []
    Cursor_Doc = []
    Cursor_Rev = []
    
    Usuario = GetUser()
    #GUI Principal.
    frame1 = Toplevel()
    frame1.resizable(False,False)
    frame1.title("A1_Fluxodoc, Olá "+ Usuario)
    frame1.iconbitmap(getcwd()+"/icons/A1Ferramentas.ico")
    w = 360 # Largura da tela da interface
    h = 200 # Altura da tela da interface
    bg = Canvas(frame1, bg="white", width=w, height=h)
    # Altura e largura da tela em que o programa está rodando
    ws = frame1.winfo_screenwidth() # largura da tela
    hs = frame1.winfo_screenheight() # altura da tela
    # Calcula o centro da tela
    x = (ws/2) - (w/2)
    y = (hs/2) - (h/2)
    # Posiciona o centro da interface no centro da tela
    frame1.geometry('%dx%d+%d+%d' % (w, h, x, y))
    lf0 = LabelFrame(frame1, text="")
    lf0.place(width=150,height=60,x=0,y=0)
    l0 = Label(lf0, text="Os")
    l0.place(x=0, y=0)
    
    Consultar = PhotoImage(file = getcwd()+"/icons/btnConsultar.png")
    Cadastrar = PhotoImage(file = getcwd()+"/icons/btnCadastrar.png")
    Atualiza()
    
    cb1 = ttk.Combobox(lf0, values=Cursor_Os ,width=20)
    cb1.place(x=0, y=20)
    cb1.bind('<KeyRelease>', on_keyrelease1)
    lf1 = LabelFrame(frame1, text="")
    lf1.place(width=150,height=60,x=0,y=50)
    l1 = Label(lf1, text="Disciplina")
    l1.place(x=0, y=0)
    
    cb2 = ttk.Combobox(lf1, values=Cursor_Sub, width=20)
    cb2.place(x=0, y=20)
    lf2 = LabelFrame(frame1, text="")
    lf2.place(width=150,height=60,x=0,y=100)
    l2 = Label(lf2, text="Documento")
    l2.place(x=0, y=0)
    
    cb3 = ttk.Combobox(lf2, values=Cursor_Doc, width=20)
    cb3.place(x=0, y=20)
    cb3.bind('<KeyRelease>', on_keyrelease2)
    lf3 = LabelFrame(frame1, text="")
    lf3.place(width=150,height=60,x=0,y=150)
    l3 = Label(lf3, text="Revisão")
    l3.place(x=0, y=0)
    
    cb4 = ttk.Combobox(lf3, values=Cursor_Rev, width=20)
    cb4.place(x=0, y=20)
    
    lf4 = LabelFrame(frame1,text="")
    lf4.place(width=210,height=210,x=150,y=0)
    b0 = Button(lf4)
    b0.config(image=Consultar, command=A1_Rev_PDF, width="150", height="60", bd=0)
    b0.place(x=30,y=20)
    
    b1 = Button(lf4)
    b1.config(image=Cadastrar, command=add_doc, width="150", height="60", bd=0)
    b1.place(x=30,y=110)
    
    Atualiza_cmb()
    
    bg.pack()
    frame1.mainloop()