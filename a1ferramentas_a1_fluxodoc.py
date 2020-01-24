# -*- coding: utf-8 -*-
"""
Created on Mon Dec  9 11:10:25 2019

not cursor.fetchone() GARANTE QUE NÃO SERÃO CADASTRADOS ITENS COM MESMO NOME
asksaveasfilename salva o arquivo com nome

@author: marcelo.filho, Luiz.Rocha
"""

<<<<<<< HEAD
from tkinter import Label, Button, ttk, LabelFrame, PhotoImage, Canvas, Toplevel, messagebox, Radiobutton, StringVar
=======
from tkinter import Label, Button, ttk, LabelFrame, PhotoImage, Canvas, Toplevel, messagebox
from os import getcwd, makedirs
from pyodbc import connect
from win32com.shell import shell, shellcon #Para verificar o nome do usuário
from tkinter import Label, Button, ttk, LabelFrame, PhotoImage, Canvas, Toplevel, messagebox, Radiobutton, StringVar, Tk
>>>>>>> a94f5941105b3552727f57c74748068988c5d806
from os import getcwd, makedirs
from pyodbc import connect
from win32com.shell import shell, shellcon #Para verificar o nome do usuário
from a1ferramentas_a1rev_pdf import compare_files3, switch_color
from tkinter.filedialog import askopenfilename
from PIL import Image, ImageTk
<<<<<<< HEAD
from shutil import copy # permite copiar arquivos de uma pasta até outra
import datetime #Permite pegar a hora e data do momento presente
=======
>>>>>>> a94f5941105b3552727f57c74748068988c5d806

def A1_FluxoDoc():
    #A seguinte função pega o nome do usuário e gera o e-mail para posterior uso
    def GetUser():
        user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
        usuario = user[9:-8]     #+"@a1.ind.br" #Caso o e-mail seja requerido
        return usuario
    
    def add_doc(): #ESSA FUNÇÃO É UTILIZADA PARA CADASTRO DE NOVOS DOCUMENTOS
        Pdate() # Atualiza o campo de área com as OS e os dados de EAP´s
        if verifica_Cad(): #UTILIZA UMA FUNÇÃO QUE VERIFICA TODOS OS CMB
            Rev = cb4.get() # Recebe a str da revisão inserida no CMB
            OS = str(cb1.get())
            EAP = cb2.get()
            des = "P:/APL/SEA/A1_Fluxodoc"
            caminho = des+"/"+OS
            try:
                makedirs(caminho)
            except:
                pass
            caminho += "/"+EAP
            try:
                makedirs(caminho)
            except:
                pass
            caminho += "/REV"+str(Rev)
            try:
                makedirs(caminho)
            except:
                pass
            path = askopenfilename() #Pega o caminho Do documento
            Ext = path.split("/")[-1].split(".")[-1] #Pega apenas a extensão do documento
            nomeDoc = path.split("/")[-1] #Pega o nome do documento
            if Ext == "pdf":
                
                cursor.execute("select * from tb_doc_documentos where tb_doc_documentos_nome=?",nomeDoc)
                if not cursor.fetchone():
                    
                    cursor.execute(f"SELECT tb_doc_subareas_pk FROM tb_doc_subareas INNER JOIN tb_doc_area WHERE tb_doc_subareas_desc = '{EAP}' AND tb_doc_area_os = '{OS}'")
                    EAPpk = cursor.fetchone()[0]
                    cursor.execute(f"insert into tb_doc_documentos(tb_doc_documentos_nome,tb_doc_documentos_tb_subareas_fk) values ('{nomeDoc}',{EAPpk})") #Salva o nome do documento com extensão no BD
                    con.commit()
                
                cursor.execute(f"select * from tb_doc_rev where tb_doc_rev_path like '%{nomeDoc}' and tb_doc_rev_rev = {Rev}")
                if not cursor.fetchone():
                    usuario = GetUser()
                    cursor.execute(f"SELECT tb_doc_documentos_pk FROM tb_doc_documentos WHERE tb_doc_documentos_nome=?",nomeDoc)
                    KEY = cursor.fetchone()[0]
                    caminho += "/"+nomeDoc
                    date = datetime.datetime.now()
                    cursor.execute(f"insert into tb_doc_rev(tb_doc_rev_rev,tb_doc_rev_path,tb_doc_rev_usuario,tb_doc_rev_tb_doc_documentos_fk,tb_doc_rev_data) values ('{Rev}','{caminho}','{usuario}',{KEY},'{date}')") #Salva na tabela de revisões o path do documento para abrir posteriormente
                    con.commit() #Commit nas mudanças realizadas
                    copy(path,caminho)
                    Atualiza_cmb() #Limpa os dados do combobox
                    messagebox.showinfo("Aviso","Documento cadastrado com sucesso!")
                    frame1.focus()
                else:
                    messagebox.showinfo("Aviso","Essa revisão de documento já foi cadastrada!")
                    frame1.focus()
            
            else:
                messagebox.showinfo("Aviso","A Extensão do documento deve ser .pdf!")
                frame1.focus()
    
    def A1_Rev_PDF(): #Verifica se os valores digitados estão realmente cadastrados no bando de dados para consulta no A1 REV  PDF
        #if verifica_Cons(str(cb1.get()), 'Os'):
            #if verifica_Cons(str(cb2.get()), 'Disciplina'):
                #if verifica_Cons(str(cb3.get()), 'Documento'):
                    #if verifica_Cons(str(cb4.get()), 'Revisão'):

                        con.close() #Fecha a conexão do BD
                        print("Chamar tela do A1 rev image")
                        a1_rev_pdf_open(cb1.get(), cb2.get(), cb3.get())                        

                    #else:
                        #messagebox.showinfo("Aviso","Esse documento já está cadastrado! Mude o nome do arquivo.")
                        #frame1.focus()
    
    def verifica_Cad(): #Verifica se os dados a ser cadastrados são válidos
        try: #Tenta converter para String
            str(cb1.get())
            str(cb2.get())
            str(cb4.get())
        except:
            messagebox.showinfo("Aviso","Informe corretamente todos os parâmetros")
            frame1.focus()
            return False
        if str(cb1.get()) == "":
            messagebox.showinfo("Aviso","Informe a Os a ser pesquisada")
            frame1.focus()
            return False
        elif str(cb2.get()) == "":
            messagebox.showinfo("Aviso","Informe corretamente todos os parâmetros")
            frame1.focus()
            return False
        elif str(cb4.get()) == "":
            messagebox.showinfo("Aviso","Informe corretamente todos os parâmetros")
            frame1.focus()
            return False
        else:
            return True
            
    def verifica_Cons(s,cmb): #Verifica se o item está cadastrado ou não no BD
        cursor.execute("select tb_doc_area_os from tb_doc_area where tb_doc_area_os like '%"+s+"'")
        Cons = [x[0] for x in cursor.fetchall()]
        if Cons != "" and len(Cons) > 0:
            return True
        else:
            messagebox.showinfo("Aviso","O Parâmetro "+ cmb + " não está cadastrado! Utilize o campo de pesquisa ou cadastre o documento.")
            frame1.focus()
            return False
    
    def Atualiza(): # Essa função atualiza os 4 dataframes dos comboboxes 
        nonlocal Cursor_Os, Cursor_Sub, Cursor_Doc, Cursor_Rev, cursor, con
        cursor.execute("select tb_doc_area_os from tb_doc_area") #Recebe as OS cadastradas
        Cursor_Os = {x[0] for x in cursor.fetchall()}
        Cursor_Os = list(Cursor_Os)
        cursor.execute("select tb_doc_subareas_desc from tb_doc_subareas") #Recebe as Sub-áreas cadastradas
        Cursor_Sub = {x[0] for x in cursor.fetchall()}
        Cursor_Sub = list(Cursor_Sub)
        cursor.execute("select tb_doc_documentos_nome from tb_doc_documentos") #Recebe os Documentos cadastrados
        Cursor_Doc = {x[0] for x in cursor.fetchall()}
        Cursor_Doc = list(Cursor_Doc)
        cursor.execute("select tb_doc_rev_rev from tb_doc_rev") #Recebe as Revisões cadastradas
        Cursor_Rev = {x[0] for x in cursor.fetchall()}
        Cursor_Rev = list(Cursor_Rev)
    
    def Atualiza_cmb(): #Insere nos comboboxes os dados atualizados pela função 'Atualiza()'
        nonlocal Cursor_Os, Cursor_Sub, Cursor_Doc, Cursor_Rev
        Atualiza()
        cb1.config(value=Cursor_Os)
        cb2.config(value=Cursor_Sub)
        cb3.config(value=Cursor_Doc)
        cb4.config(value=Cursor_Rev)

    def on_keyrelease1(event): #Habilita busca dinâmica pelos comboboxes
        cursor.execute("select tb_doc_area_os from tb_doc_area where tb_doc_area_os like '"+str(event.widget.get())+"%'") #busca os valores iniciados pelo valor digitado
        pesquisa = [x[0] for x in cursor.fetchall()] # Retorna array com os dados da pesquisa
        cb1.config(value=pesquisa) 
    
    def on_keyrelease3(event): #Habilita busca dinâmica pelos comboboxes
        cursor.execute("select tb_doc_documentos_nome from tb_doc_documentos where tb_doc_documentos_nome like '"+str(event.widget.get())+"%'") #busca os valores iniciados pelo valor digitado
        pesquisa = [x[0] for x in cursor.fetchall()] # Retorna array com os dados da pesquisa
        cb3.config(value=pesquisa)
    
    def onselect1(event): #Assim que uma OS é selecionada no primeiro campo, uma pesquisa é realizada com as eap´s, não vai dar problema, uma vez que o banco é atualizado toda vez
        global Cursor_Sub
        if cb1.get() != '':
            con3 = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_msys;USER=root;PASSWORD=lembrei")
            cursor3 = con3.cursor()
            cursor3.execute("SELECT eap_nome FROM eap LEFT JOIN proposta ON eap.id_proposta = proposta.id_proposta WHERE id_os like '"+cb1.get()+"%'")
            pesquisa = [x[0] for x in cursor3.fetchall()] # Retorna array com os dados da pesquisa
            cb2.config(value=pesquisa)
    
    def onselect2(event): #Assim que uma EAP/subárea é selecionada uma pesquisa é realizada com os documentos
        global Cursor_Doc
        if cb2.get() != '':
            con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
            cursor = con.cursor()
            cursor.execute("SELECT tb_doc_documentos_nome FROM tb_doc_documentos INNER JOIN tb_doc_subareas on tb_doc_subareas_pk = tb_doc_documentos_tb_subareas_fk WHERE tb_doc_subareas_desc like '"+cb2.get()+"%'")
            pesquisa = [x[0] for x in cursor.fetchall()] # Retorna array com os dados da pesquisa
            cb3.config(value=pesquisa)
    
    def onselect3(event): #Assim que um Documento é selecionado, uma pesquisa é realizada com as revisões
        global Cursor_Rev
        if cb3.get() != '':
            con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
            cursor = con.cursor()
            cursor.execute("SELECT tb_doc_rev_rev FROM tb_doc_rev INNER JOIN tb_doc_documentos on tb_doc_rev_tb_doc_documentos_fk = tb_doc_documentos_pk WHERE tb_doc_documentos_nome like '"+cb3.get()+"%'")
            pesquisa = [x[0] for x in cursor.fetchall()] # Retorna array com os dados da pesquisa
            cb3.config(value=pesquisa)
    
    def create(path): #Função que cria um novo diretório
        nonlocal existe
        try:
            makedirs(path)
        except FileExistsError:
            existe = True
        pass
<<<<<<< HEAD

    def Pdate(): #Essa função faz o update do banco DB_MATERIALS com os da intranet e EAP´s do banco MSYS
        #Conexão com o banco de dados DB_INTRANET
        con2 = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_intranet;USER=root;PASSWORD=lembrei")
        cursor2 = con2.cursor()
        
        #Puxa apenas os números das OS que estão ativas 
        cursor2.execute("select tb_os_num_os from tb_os where tb_os_exibir = 'sim' and tb_os_tipo = 'os'")
        intraOs = [x[0] for x in cursor2.fetchall()]
        #Puxa as descrições das OS acima 
        cursor2.execute("select tb_os_descricao from tb_os where tb_os_exibir = 'sim' and tb_os_tipo = 'os'")
        descOs = [x[0] for x in cursor2.fetchall()]
        #Estabelece conexão com o banco de dados DB_MSYS
        con3 = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_msys;USER=root;PASSWORD=lembrei")
        cursor3 = con3.cursor()
        
        for x in range (0,len(intraOs)): #Varre todas as OS pelo número, cadastra no banco DB_MATERIALS e ainda puxa as EAP´s em função das OS
                
            cursor.execute(f"select tb_doc_area_os from tb_doc_area where tb_doc_area_os like '%{intraOs[x]}'")
            if not cursor.fetchone():

                cursor.execute(f"select tb_doc_area_descricao from tb_doc_area where tb_doc_area_descricao like '%{descOs[x]}'")
                if not cursor.fetchone():

                    try:
                        cursor3.execute(f"SELECT eap_nome FROM eap LEFT JOIN proposta ON eap.id_proposta = proposta.id_proposta WHERE id_os like '{intraOs[x]}%'")
                        EapNome = [y[0] for y in cursor3.fetchall()]
                        
                        if EapNome: #Caso haja EAP´s associadas à OS em questão
                            cursor.execute(f"insert into tb_doc_area(tb_doc_area_os,tb_doc_area_descricao) values ('{intraOs[x]}','{descOs[x]}')")
                            con.commit()
                            cursor.execute(f"select tb_doc_area_pk from tb_doc_area where tb_doc_area_os = '{intraOs[x]}'")
                            pk = cursor.fetchone()[0]
                            for k in range (0,len(EapNome)): #Varre as 'k' EAP´s e as cadastra no BD
                                if EapNome[k] != 'null' or EapNome[k] != '' or EapNome[k] != []: #Cadastra só se não for vazio ou nulo
                                    cursor.execute(f"insert into tb_doc_subareas(tb_doc_subareas_desc,tb_doc_subareas_tb_area_fk) values ('{EapNome[k]}',{pk})")
                                    con.commit()
                        else:
                            next
                    except:
                        next
        con2.close() #Fecha a comunicação com o DB_intranet
        con3.close() #Fecha a comunicação com o DB_MSYS
    
    try: #AO INICIAR O PROGRAMA HÁ UM TENTATIVA DE CONEXÃO COM O BD
=======
    try:
>>>>>>> a94f5941105b3552727f57c74748068988c5d806
        con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
        cursor = con.cursor()
    except:
        messagebox("Erro","Não há conexão com o banco de dados")
        exit
    
    Pdate() #Atualiza o banco de dados assim que o programa é iniciado, para que não haja necessidade de cadastrar periodimente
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
    frame1.focus_set()
    frame1.grab_set()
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
    
    Consultar = PhotoImage(file = getcwd()+"/icons/btnConsultar.png") #Carrega o botão de Consultar da pasta icons
    Cadastrar = PhotoImage(file = getcwd()+"/icons/btnCadastrar.png") #Carrega o botão de Cadastrar da pasta icons
    Atualiza()
    
    cb1 = ttk.Combobox(lf0, values=Cursor_Os ,width=20)
    cb1.place(x=0, y=20)
    cb1.bind('<KeyRelease>', on_keyrelease1)
    cb1.bind('<<ComboboxSelected>>', onselect1)
    
    lf1 = LabelFrame(frame1, text="")
    lf1.place(width=150,height=60,x=0,y=50)
    l1 = Label(lf1, text="Disciplina")
    l1.place(x=0, y=0)
    
    cb2 = ttk.Combobox(lf1, values=Cursor_Sub, width=20)
    cb2.place(x=0, y=20)
    cb2.bind('<<ComboboxSelected>>', onselect2)
    lf2 = LabelFrame(frame1, text="")
    lf2.place(width=150,height=60,x=0,y=100)
    l2 = Label(lf2, text="Documento")
    l2.place(x=0, y=0)
    
    cb3 = ttk.Combobox(lf2, values=Cursor_Doc, width=20)
    cb3.place(x=0, y=20)
    cb3.bind('<KeyRelease>', on_keyrelease3)
    cb3.bind('<<ComboboxSelected>>', onselect3)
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

def a1_rev_pdf_open(os, sub_area, doc):
    def prev_image(): # Essa função é responsável pelo pré-processamento da primeira imagem 
        nonlocal seq_img
        nonlocal pos
        nonlocal RGB, R, G, B
        if pos > 0:
            pos -= 1
        else:
            return
        img = seq_img[pos]
        RGB = switch_color(img, "RGB")
        R = switch_color(img, "Old")
        G = switch_color(img, "New")
        B = switch_color(img, "Cmt")
        color_options()
    
    def next_image(): # Processa as próximas imagens
        nonlocal seq_img
        nonlocal pos
        nonlocal RGB, R, G, B
        if pos < len(seq_img)-1:
            pos += 1
        else:
            return
        img = seq_img[pos]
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
        f_lf2_cont_canv_frame_l1.config(image=photo)
        f_lf2_cont_canv_frame_l1.image = photo
        f_lf2_cont_canv_frame_l1.update()
    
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
    
    def get_arqs():
        nonlocal seq_img
        nonlocal pos
        pos = 1
        seq_img = compare_files3(values[int(f_lf1_c1.get())], values[int(f_lf1_c2.get())])
        prev_image()
    
    seq_img = []
    pos = 1
    RGB, R, G, B = 0, 0, 0, 0
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
    cursor = con.cursor()
    cursor.execute(f"""select tb_doc_rev.tb_doc_rev_rev, tb_doc_rev.tb_doc_rev_path from tb_doc_area inner join (tb_doc_subareas inner join (tb_doc_documentos inner join tb_doc_rev
                    on tb_doc_documentos.tb_doc_documentos_pk = tb_doc_rev.tb_doc_rev_tb_doc_documentos_fk) 
                    on tb_doc_subareas.tb_doc_subareas_pk = tb_doc_documentos.tb_doc_documentos_tb_subareas_fk) 
                    on tb_doc_area.tb_doc_area_pk = tb_doc_subareas.tb_doc_subareas_tb_area_fk
                    where tb_doc_area.tb_doc_area_os = '{os}' and tb_doc_subareas.tb_doc_subareas_desc = '{sub_area}' and  tb_doc_documentos.tb_doc_documentos_nome = '{doc}'""")
    values = cursor.fetchall()
    values.sort()
    values = {x[0]:x[1] for x in values}
    #values = {1:'U:/Programas/A1RevPDF/teste6/Revisão 1/3142.P.FLX.0006.pdf', 2:'U:/Programas/A1RevPDF/teste6/Revisão 2/3142.P.FLX.0006.pdf'}
    #GUI Revisar Arquivo.
    frame = Toplevel()
    frame.resizable(False,False)
    frame.title("A1RevPDF")
    frame.focus_set()
    frame.grab_set()
    f_bg = Canvas(frame, width=1010, height= 800)
    sel = StringVar()
    f_lf1 = LabelFrame(frame, text="Select")
    f_lf1.place(x=5, y=0, width=1000, height=50)
    f_lf1_r0 = Radiobutton(f_lf1, text="RGB", anchor="nw",variable=sel, value="RGB")
    f_lf1_r0.place(height=20,x=0,y=0)
    f_lf1_r1 = Radiobutton(f_lf1, text="Inserido", anchor="nw",variable=sel, value="New")
    f_lf1_r1.place(height=20,x=50,y=0)
    f_lf1_r2 = Radiobutton(f_lf1, text="Removido", anchor="nw",variable=sel, value="Old")
    f_lf1_r2.place(height=20,x=120,y=0)
    f_lf1_r3 = Radiobutton(f_lf1, text="Comentado", anchor="nw",variable=sel, value="Cmt")
    f_lf1_r3.place(height=20,x=200,y=0)
    f_lf1_b0 = Button(f_lf1, text="Switch Color", command=color_options)
    f_lf1_b0.place(width=100, height=25, x=300, y=0)
    f_lf1_b1 = Button(f_lf1, text="Prev", command=prev_image)
    f_lf1_b1.place(width=50, height=25, x=400, y=0)
    f_lf1_b2 = Button(f_lf1, text="Next", command=next_image)
    f_lf1_b2.place(width=50, height=25, x=450, y=0)    
    f_lf1_c1 = ttk.Combobox(f_lf1, values=list(values.keys()))
    f_lf1_c1.place(width=50, height=25, x=500, y=0)
    f_lf1_c2 = ttk.Combobox(f_lf1, values=list(values.keys()))
    f_lf1_c2.place(width=50, height=25, x=550, y=0) 
    f_lf1_b2 = Button(f_lf1, text="Compare", command=get_arqs)
    f_lf1_b2.place(width=60, height=25, x=600, y=0)  
    f_lf2 = LabelFrame(frame, text="Image")
    f_lf2.place(x=5, y=50, width=1000, height=750)
    f_lf2_cont = ttk.Frame(f_lf2)
    f_lf2_cont_canv = Canvas(f_lf2_cont, width=1000, height=750)
    f_lf2_cont_sby = ttk.Scrollbar(f_lf2_cont, orient="vertical", command=f_lf2_cont_canv.yview)
    f_lf2_cont_sbx = ttk.Scrollbar(f_lf2_cont, orient="horizontal", command=f_lf2_cont_canv.xview)
    f_lf2_cont_canv_frame = ttk.Frame(f_lf2_cont_canv)
    f_lf2_cont_canv_frame.bind(
        "<Configure>",
        lambda e: f_lf2_cont_canv.configure(
            scrollregion=f_lf2_cont_canv.bbox("all")
        )
    )
    f_lf2_cont_canv.create_window((0, 0), window=f_lf2_cont_canv_frame, anchor="nw")
    f_lf2_cont_canv.configure(yscrollcommand=f_lf2_cont_sby.set, xscrollcommand=f_lf2_cont_sbx.set)
    f_lf2_cont_canv_frame_l1 = ttk.Label(f_lf2_cont_canv_frame, text="Image")
    f_lf2_cont_canv_frame_l1.bind("<Button-1>", motion)
    f_lf2_cont.pack()
    f_lf2_cont_sbx.pack(side="bottom", fill="x")
    f_lf2_cont_sby.pack(side="right", fill="y")
    f_lf2_cont_canv.pack(side="left", fill="both", expand=True)
    f_lf2_cont_canv_frame_l1.pack(side="left", fill="both")
    f_bg.pack()
    frame.mainloop()
