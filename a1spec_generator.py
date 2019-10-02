# -*- coding: utf-8 -*-
"""
Created on Wed Jul 31 14:40:34 2019

@author: luiz.rocha
"""

#Importando Biblioteca

from tkinter import (Tk, Menu, Toplevel, Label, Button, Entry, Listbox, 
                     Scrollbar, Checkbutton, ttk, LabelFrame, Canvas, 
                     messagebox, IntVar)
from os import listdir, getcwd, startfile
from pandas import read_csv, DataFrame, ExcelFile
from pyodbc import connect
from tkinter.filedialog import askdirectory, askopenfilename
from docx import Document
from docx.shared import Pt #PARA FORMATAR FONTE
from docx.enum.table import WD_ALIGN_VERTICAL # Para formatar alinhamentos


Reg = 0 # Variável que conta o número de registros no Label Frame 8


def login_a1spec():
    #-- Realiza login se a senha estiver correta --

    if f0_e1.get() == "":
        frame0.destroy()
    else:
        return
    file = ""
    #-- Declarando dataframe com valores iniciais --#
    data = DataFrame({"spec_tip":["TJUA"], "spec_dmin":[0], "spec_dmax":[0],"spec_sch":[0], "spec_ext":[0],
                                       "spec_fab":[0], "spec_mat":[0], "spec_gr":[0], 
                                       "spec_adc":[0], "spec_ncst":[0], "spec_nmat":[0]})
    con = connect("DRIVER={MySQL ODBC 8.0 ANSI DRIVER};SERVER=localhost;DATABASE=db_spec;USER=root;PASSWORD=luiz1234")
    #con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_spec;USER=dbspec;PASSWORD=BJurKgK8l2I3bsWXwBM9")
    
    cursor = con.cursor()    
    
    def edit_spec():
        nonlocal file
        #Registra o material na spec.
        def register():
            nonlocal data
            global Reg
            if cb1.get() != "":
                if cb3.get() != "-":
                    global Reg

                    #--Pega os valores dos campos do formulário e os associa a um dicionário--#
                    df = DataFrame({"spec_tip":[cb1.get()], "spec_dmin":[cb3.get()], "spec_dmax":[cb4.get()],"spec_sch":[cb9.get()], "spec_ext":[cb10.get()],
                                                "spec_fab":[cb8.get()], "spec_mat":[cb6.get()], "spec_gr":[cb7.get()],
                                                "spec_adc":[cb11.get()], "spec_ncst":[cb2.get()], "spec_nmat":[cb5.get()]})
                    #-------------------------------------------------------------------------#
                    
                    for key in df.keys():
                        if df[key].isin([""]).any():
                            area = data[data["spec_tip"]==cb1.get()]
                            row = area[area["spec_dmin"]==cb3.get()].iloc[0]
                            df.update(DataFrame({key:[row[key]]}))
                    data = data.append(df, ignore_index=True, sort=False)
                    data = data.drop_duplicates(["spec_tip", "spec_dmin"], keep="last")
                    data = data.dropna()
                    data = data.sort_values(by=["spec_tip","spec_dmin"])
                    values = list({x for x in data["spec_adc"]})
                    cb11.configure(values=values)
                    
                    messagebox.showinfo("aviso", "Item cadastrado com Sucesso!")
                    Reg = Reg + 1
                    l11 = Label(lf8, text="O número de Itens cadastrados é: " + str(Reg),anchor="nw",font=("Arial",10))
                    l11.place(x=120, y=15)

  
                else:
                    messagebox.showinfo("aviso", "Selecione uma opção para o diâmetro menor!")
                    return
            else:
               messagebox.showinfo("aviso", "Selecione uma opção para o diâmetro menor!")
               return 
                
        #Gera o arquivo com os materiais registrados.
        def generate():
            nonlocal data
            nonlocal file
            #Arquivo deve sair em formato .docx com o template da A1 para specs.
            if file != "":
                data.to_csv(getcwd()+"/spec_list/"+file+".csv", index=False, compression="gzip")
                #document = Dispatch("Word.Application")
                #document.Open(getcwd()+"/spec_template.docx")
                document = Document(getcwd()+"/spec_template.docx")
                table = document.tables[0]
                m = 8
                # FORMATANDO TEXTO PARA ARIAL NARROW 9
                style = document.styles['Normal']
                font = style.font
                font.name = 'Arial Narrow'
                font.size = Pt(9)
                table.cell(0, 20).text = file

                # Mesclando células 
                table.cell(m, 17).merge(table.cell(m,19))
                
                #Juntas
                table.cell(4, 0).text = "JUNTAS:"
                spec_tip = data[data["spec_tip"].str.contains("TJU")]
                table.cell(4, 0).alignment=WD_ALIGN_VERTICAL.CENTER
                #Parafusos
                table.cell(5, 0).text = "PARAFUSOS:"
                spec_tip = data[data["spec_tip"].str.contains("MPA")]
                table.cell(5, 0).alignment=WD_ALIGN_VERTICAL.CENTER
                #Conexões
                n=m # 'N' é o contador auxiliar das linhas que não permite linhas sem dados no Word
                spec_tip = data[data["spec_tip"].str.contains("TA|TB|TC|TL|TM|TN|TP|TR|TS|TT")]
                table.cell(m, 0).text = "CONEXÕES"
                for index, row in spec_tip.iterrows():
                    if row["spec_tip"][:3] != "TTU":
                        table.cell(m, 2).text = row["spec_dmin"]
                        table.cell(m, 4).text = row["spec_dmax"]
                        table.cell(m, 6).text = row["spec_sch"]
                        table.cell(m, 8).text =  row["spec_ext"]
                        table.cell(m, 11).text = row["spec_fab"]
                        table.cell(m, 14).text = row["spec_ncst"]
                        table.cell(m, 17).text = row["spec_mat"]+"-"+row["spec_nmat"]+"-"+row["spec_gr"]
                        table.cell(m, 20).text = row["spec_adc"]
                        # O programa mescla as células em função da formatação do Template (realizado manualmente)
                        table.cell(m, 2).merge(table.cell(m,3))
                        table.cell(m, 4).merge(table.cell(m,5))
                        table.cell(m, 6).merge(table.cell(m,7))
                        table.cell(m, 8).merge(table.cell(m,10))
                        table.cell(m, 11).merge(table.cell(m,13))
                        table.cell(m, 14).merge(table.cell(m,16))
                        table.cell(m, 17).merge(table.cell(m,19))
                        table.add_row()
                        m+=1 # Incrementa Linha
                
                try:
                    table.cell(n, 0).merge(table.cell(m-1,1))       
                except:
                    pass
                #União
                # Criando uma linha padrão na tabela
                table.add_row()
                table.cell(m, 0).text = "UNIÃO"
                spec_tip = data[data["spec_tip"].str.contains("TUN")]
                table.cell(m, 2).text = spec_tip["spec_dmin"]
                table.cell(m, 4).text = spec_tip["spec_dmax"]
                table.cell(m, 6).text = spec_tip["spec_sch"]
                table.cell(m, 8).text =  spec_tip["spec_ext"]
                table.cell(m, 11).text = spec_tip["spec_fab"]
                table.cell(m, 14).text = spec_tip["spec_ncst"]
                table.cell(m, 17).text = spec_tip["spec_mat"]+"-"+spec_tip["spec_nmat"]+"-"+spec_tip["spec_gr"]
                table.cell(m, 20).text = spec_tip["spec_adc"]
                # O programa mescla as células em função da formatação do Template (realizado manualmente)
                table.cell(m, 2).merge(table.cell(m,3))
                table.cell(m, 4).merge(table.cell(m,5))
                table.cell(m, 6).merge(table.cell(m,7))
                table.cell(m, 8).merge(table.cell(m,10))
                table.cell(m, 11).merge(table.cell(m,13))
                table.cell(m, 14).merge(table.cell(m,16))
                table.cell(m, 17).merge(table.cell(m,19))
                table.cell(m, 0).merge(table.cell(m,1))
                m+=1
                #Flanges
                n=m
                table.cell(m, 0).text = "FLANGES"
                spec_tip = data[data["spec_tip"].str.contains("TF")]
                for index, row in spec_tip.iterrows():
                    # Criando uma linha padrão na tabela
                    table.add_row()
                    table.cell(m, 1).text = row["spec_tip"].replace("TF","")
                    table.cell(m, 2).text = row["spec_dmin"]
                    table.cell(m, 4).text = row["spec_dmax"]
                    table.cell(m, 6).text = row["spec_sch"]
                    table.cell(m, 8).text =  row["spec_ext"]
                    table.cell(m, 11).text = row["spec_fab"]
                    table.cell(m, 14).text = row["spec_ncst"]
                    table.cell(m, 17).text = row["spec_mat"]+"-"+row["spec_nmat"]+"Gr-"+row["spec_gr"]
                    table.cell(m, 20).text = row["spec_adc"]
                    # O programa mescla as células em função da formatação do Template (realizado manualmente)
                    table.cell(m, 2).merge(table.cell(m,3))
                    table.cell(m, 4).merge(table.cell(m,5))
                    table.cell(m, 6).merge(table.cell(m,7))
                    table.cell(m, 8).merge(table.cell(m,10))
                    table.cell(m, 11).merge(table.cell(m,13))
                    table.cell(m, 14).merge(table.cell(m,16))
                    table.cell(m, 17).merge(table.cell(m,19))
                    m+=1
                try:
                    table.cell(n, 0).merge(table.cell(m-1,0))
                except:
                    pass
                #Tubos
                n=m
                table.cell(m, 0).text = "TUBOS"
                spec_tip = data[data["spec_tip"].str.contains("TTU")]
                for index, row in spec_tip.iterrows():
                    # Criando uma linha padrão na tabela
                    table.add_row()
                    table.cell(m, 2).text = row["spec_dmin"]
                    table.cell(m, 4).text = row["spec_dmax"]
                    table.cell(m, 6).text = row["spec_sch"]
                    table.cell(m, 8).text =  row["spec_ext"]
                    table.cell(m, 11).text = row["spec_fab"]
                    table.cell(m, 14).text = row["spec_ncst"]
                    table.cell(m, 17).text = row["spec_mat"]+"-"+row["spec_nmat"]+"-"+row["spec_gr"]
                    table.cell(m, 20).text = row["spec_adc"]
                    # O programa mescla as células em função da formatação do Template (realizado manualmente)
                    table.cell(m, 2).merge(table.cell(m,3))
                    table.cell(m, 4).merge(table.cell(m,5))
                    table.cell(m, 6).merge(table.cell(m,7))
                    table.cell(m, 8).merge(table.cell(m,10))
                    table.cell(m, 11).merge(table.cell(m,13))
                    table.cell(m, 14).merge(table.cell(m,16))
                    table.cell(m, 17).merge(table.cell(m,19))
                    m+=1
                try:
                    table.cell(n, 0).merge(table.cell(m-1,1))
                except:
                    pass
                table.cell(m, 0).text = "VÁLVULAS"
                table.cell(m, 0).merge(table.cell(m,1))
                table.cell(m, 2).merge(table.cell(m,20))
                table.add_row()
                m+=1
                table.cell(m, 0).text = "NOTAS"
                table.cell(m, 0).merge(table.cell(m,1))
                table.cell(m, 2).merge(table.cell(m,20))
                saveas = askdirectory()
                saveas = getcwd()
                #file= "teste_spec"
                document.save(f"{saveas}/{file}.docx")
                startfile(f"{saveas}/{file}.docx")
        
        def tip_values(value):
            cursor.execute(f"""select id_norm_PK from spec_norm_group inner join spec_norm
                           on spec_norm_group.id_norm_group_PK = spec_norm.id_norm_group_FK
                           where spec_norm_group.id_material_FK = '{value}' and spec_norm.id_norm_group_FK = '{value+'CST'}';""")
            cb2.configure(values=["-"])
            cb3.configure(values=["-"])
            cb4.configure(values=["-"])
            cb5.configure(values=["-"])
            cb6.configure(values=["-"])
            cb7.configure(values=["-"])
            cb8.configure(values=["-"])
            cb9.configure(values=["-"])
            cb10.configure(values=["-"])
            cb11.configure(values=["-"])
            cb2.set("-")
            cb2.configure(values=[x[0] for x in cursor.fetchall()]) # 'X' Recebe o valor de cada linha, uma vez que ele também é uma lista (Tuple), pegando apenas o valor da posição 0
            cb5.set("-")
            cursor.execute(f"""select id_norm_PK from spec_norm_group inner join spec_norm
                           on spec_norm_group.id_norm_group_PK = spec_norm.id_norm_group_FK
                           where spec_norm_group.id_material_FK = '{value}' and spec_norm.id_norm_group_FK = '{value+'MAT'}';""")
            cb5.configure(values=[x[0] for x in cursor.fetchall()])
            cb3.set("-")
            cb4.set("-")
            cb6.set("-")
            cb7.set("-")
            cb8.set("-")
            cb9.set("-")
            cb10.set("-")
            cb11.set("-")
        def const_values(value):
            cb3.configure(values=["-"])
            cb4.configure(values=["-"])
            cb8.configure(values=["-"])
            cb9.configure(values=["-"])
            cb10.configure(values=["-"])
            cb3.set("-")
            cb4.set("-")
            cb8.set("-")
            cb9.set("-")
            cb10.set("-")
            cursor.execute("""select desc_attrib, value_attrib from spec_attrib_group inner join spec_attrib 
                           on spec_attrib_group.id_attrib_group_PK = spec_attrib.id_attrib_group_FK where spec_attrib_group.id_norm_FK =?""",value)
            db_spec = cursor.fetchall()
            if db_spec:
                dict_row = {y[0]:[x[1] for x in db_spec if x[0] == y[0]] for y in db_spec} # Y[0] é a descrição do atributo
                cb3.configure(values=[x for x in dict_row.get("Dim")])
                cb4.configure(values=[x for x in dict_row.get("Dim")])
                values = [x for x in dict_row.get("Fab")]
                values.append("-")
                values.append("")
                cb8.configure(values=values)
                values = [x for x in dict_row.get("Sch")]
                values.append("-")
                values.append("")
                cb9.configure(values=values)
                values = [x for x in dict_row.get("Ext")]
                values.append("-")
                values.append("")
                cb10.configure(values=values)
        def mat_values(value):
            cb6.configure(values=["-"])
            cb7.configure(values=["-"])
            cb6.set("-")
            cb7.set("-")
            cursor.execute("""select desc_attrib, value_attrib from spec_attrib_group inner join spec_attrib 
                           on spec_attrib_group.id_attrib_group_PK = spec_attrib.id_attrib_group_FK where spec_attrib_group.id_norm_FK =?""",value)
            db_spec = cursor.fetchall()
            if db_spec:
                dict_row = {y[0]:[x[1] for x in db_spec if x[0] == y[0]] for y in db_spec}
                cb6.configure(values=[x for x in dict_row.get("Mat")])
                values = [x for x in dict_row.get("Gr")]
                values.append("-")
                values.append("")
                cb7.configure(values=values)
    
        #Update GUI SpecGenerator.
        root.title("A1 SPEC GENERATOR - "+file)
        root.winfo_screenheight()
        lf0 = LabelFrame(root_frame, text="")
        lf0.place(width=450,height=60,x=0,y=0)
        l1 = Label(lf0, text="Item")
        l1.place(x=0, y=0)
        cursor.execute("select id_material_PK from spec_material")
        cb1 = ttk.Combobox(lf0, values=[x[0] for x in cursor.fetchall()], width=10)
        cb1.place(x=0, y=20)
        cb1.bind('<<ComboboxSelected>>', lambda values: tip_values(cb1.get()))
        lf1 = LabelFrame(root_frame, text="")
        lf1.place(width=400,height=60,x=0,y=50)
        l2 = Label(lf1, text="Norma de construção")
        l2.place(x=0, y=0)
        cb2 = ttk.Combobox(lf1, values=["-"], width=20)
        cb2.place(x=0, y=20)
        cb2.bind('<<ComboboxSelected>>', lambda values: const_values(cb2.get()))
        l3 = Label(lf1, text="Diâmetro min")
        l3.place(x=150, y=0)
        cb3 = ttk.Combobox(lf1, values=["-"], width=10)
        cb3.place(x=150, y=20)
        l4 = Label(lf1, text="Diâmetro max")
        l4.place(x=250, y=0)
        cb4 = ttk.Combobox(lf1, values=["-"], width=10)
        cb4.place(x=250, y=20)
        lf2 = LabelFrame(root_frame, text="")
        lf2.place(width=400,height=60,x=0,y=100)
        l5 = Label(lf2, text="Norma de material")
        l5.place(x=0, y=0)
        cb5 = ttk.Combobox(lf2, values=["-"], width=20)
        cb5.place(x=0, y=20)
        cb5.bind('<<ComboboxSelected>>', lambda values: mat_values(cb5.get()))
        l6 = Label(lf2, text="Material")
        l6.place(x=150, y=0)
        cb6 = ttk.Combobox(lf2, values=["-"], width=10)
        cb6.place(x=150, y=20)
        lf3 = LabelFrame(root_frame, text="")
        lf3.place(width=400,height=60,x=0,y=150)
        l7 = Label(lf3, text="Grau")
        l7.place(x=0, y=0)
        cb7 = ttk.Combobox(lf3, values=["-"], width=10)
        cb7.place(x=0, y=20)
        lf4 = LabelFrame(root_frame, text="")
        lf4.place(width=400,height=60,x=0,y=200)
        l8 = Label(lf4, text="Fabricação")
        l8.place(x=0, y=0)
        cb8 = ttk.Combobox(lf4, values=["-"], width=10)
        cb8.place(x=0, y=20)
        lf5 = LabelFrame(root_frame, text="")
        lf5.place(width=400,height=60,x=0,y=250)
        l9 = Label(lf5, text="Espessura ou Classe")
        l9.place(x=0, y=0)
        cb9 = ttk.Combobox(lf5, values=["-"], width=10)
        cb9.place(x=0, y=20)
        lf6 = LabelFrame(root_frame, text="")
        lf6.place(width=400,height=60,x=0,y=300)
        l10 = Label(lf6, text="Extremidade")
        l10.place(x=0, y=0)
        cb10 = ttk.Combobox(lf6, values=["-"], width=10)
        cb10.place(x=0, y=20)
        lf7 = LabelFrame(root_frame, text="")
        lf7.place(width=400,height=60,x=0,y=350)
        l11 = Label(lf7, text="Notas")
        l11.place(x=0, y=0)
        cb11 = ttk.Combobox(lf7, values=["-"], width=10)
        cb11.place(x=0, y=20)
        lf8 = LabelFrame(root_frame, text="")
        lf8.place(width=400,height=60,x=0,y=400)
        b1 = Button(lf8, text="Generate", bg="orange", command=generate)
        b1.place(x=0, y=0)
        b1 = Button(lf8, text="Register", bg="orange", command=register)
        b1.place(x=55, y=0)

        l11 = Label(lf8, text="O número de Itens cadastrados é: " + str(Reg),anchor="nw",font=("Arial",10))
        l11.place(x=120, y=15)


        # Três botões foram inseridos para permitir alterações do usuário no catálogo de normas da Spec
    
    def new_spec():
        def close_new():
            nonlocal file
            nonlocal data
            file = f1_e1.get()
            for arq in listdir(getcwd()+"\spec_list"):
                if file in arq.split(".")[0] or file == "":
                    messagebox.showinfo("aviso", f"Já existe uma Spec com o nome {file}!")
                    return
            else:
                frame1.destroy()
                file+="-r0"
                data = DataFrame({})
                edit_spec()
        
        #GUI NewSpec.
        frame1 = Toplevel()
        frame1.title("New Spec")
        frame1.resizable(False,False)
        frame1.focus_set()
        frame1.grab_set()
        f1_l1 = Label(frame1, text="Spec Name")
        f1_l1.pack(side="left")
        f1_e1 = Entry(frame1, width=15)
        f1_e1.pack(side="left")
        f1_b1 = Button(frame1, text="Create new", bg="orange", command=close_new)
        f1_b1.pack(side="left")
        frame1.mainloop()

    def mod_spec():
        def close_mod():
            nonlocal file
            nonlocal data
            file = f2_lst1.get(f2_lst1.curselection()[0])
            try:
                data = read_csv(getcwd()+"/spec_list/"+file+".csv", compression="gzip")
            except:
                messagebox.showinfo("aviso", f"Spec {file} está corrompida!")
                return
            if c1_var.get():
                file = file.replace(file.split("-")[-1], "r"+str(int(file.split("-")[-1].replace("r",""))+1))
                for arq in listdir(getcwd()+"\spec_list"):
                    if file in arq.split(".")[0] or file == "":
                        data = DataFrame({})
                        messagebox.showinfo("aviso", f"Já existe uma Spec com o nome {file}!")
                        file = ""
                        
            Lf_box.destroy()
            edit_spec()
        
        #Update GUI SpecGenerator.
        root.title("A1 SPEC GENERATOR - "+file)
        root.winfo_screenheight()
        
        #Atualiza os dados
        
        
        #GUI ModSpec. REDU
        #frame2 = Toplevel()
        #frame2.title("Modify Spec")
        #frame2.resizable(False,False)
        #frame2.focus_set()
        #frame2.grab_set()
        Lf_box = LabelFrame(root,text="")
        Lf_box.place(width=400,height=320,x=0,y=125)
        c1_var = IntVar()
        f2_sby1 = Scrollbar(Lf_box)
        f2_sby1.pack(side="left")
        f2_sbx1 = Scrollbar(Lf_box, orient="horizontal")
        f2_sbx1.pack(side="bottom")
        f2_lst1 = Listbox(Lf_box, yscrollcommand = f2_sby1.set, xscrollcommand = f2_sbx1.set)
        f2_lst1.pack(side="left")
        f2_sby1.config(command = f2_lst1.yview)
        f2_sbx1.config(command = f2_lst1.xview)
        f2_c1 = Checkbutton(Lf_box, text="REV", variable=c1_var, onvalue=True, offvalue=False)
        f2_c1.pack(side="left")
        f2_lst1.delete(0, "end")
        for arq in listdir(getcwd()+"\spec_list"):
            f2_lst1.insert("end", arq.split(".")[0])
        f2_b1 = Button(Lf_box, text="Modify", bg="orange", command=close_mod)
        f2_b1.pack(side="left")
        root.mainloop()
    
    def consult_spec():
        nonlocal file
        del_list = []
        def consult():
            nonlocal data
            for i in f3_lst1.get_children():
                f3_lst1.delete(i)
            if file != "":
                tip = f3_cb1.get() 
                for index, row in data.iterrows():
                    if tip == "-" or tip == row.iloc[0]:
                        f3_lst1.insert("", "end", values=[row.iloc[i] for i in range(data.shape[1])])
            else:
                messagebox.showinfo("aviso", "Nenhuma Spec foi selecionada!")
                return
        
        #Seleciona multiplos materiais na spec.
        def mult_select():
            nonlocal del_list
            def del_mut():
                nonlocal data
                nonlocal del_list
                for row in del_list:
                    malha = data[data["spec_tip"]==row[0]]
                    index = malha[malha["spec_dmin"]==row[1]].index[0]
                    data = data.drop(index=index)
                del_list = []
                consult()
            f3_b2.config(command=del_mut)
            for item in f3_lst1.selection():
                index, value = item, f3_lst1.item(item, "values")[:2]
            if value in del_list:
                del_list.remove(value)
                f3_lst1.item(index, text=" ")
            else:
                del_list.append(value)
                f3_lst1.item(index, text="X")
        
        #GUI ConsultSpec.
        frame3 = Toplevel()
        frame3.title("Consult Spec")
        cursor.execute("select id_material_PK from spec_material")
        values = [x[0] for x in cursor.fetchall()]
        values.append("-")
        f3_cb1 = ttk.Combobox(frame3, values=values)
        f3_cb1.place(x=0, y=0)
        f3_cb1.bind('<<ComboboxSelected>>', lambda event: consult())
        f3_lf1 = LabelFrame(frame3, text="")
        f3_lf1.place(relheight=1.0, relwidth=1.0, x=0, y=50)
        f3_sby1 = Scrollbar(f3_lf1)
        f3_sby1.place(relheight=1.0, width=20, height=-70, x=0, y=20)
        f3_sbx1 = Scrollbar(f3_lf1, orient="horizontal")
        f3_sbx1.place(height=20, relwidth=1.0, x=0, y=0)
        f3_lst1 = ttk.Treeview(f3_lf1, yscrollcommand = f3_sby1.set, xscrollcommand = f3_sbx1.set, 
                               columns=("1","2","3","4","5","6","7","8","9","10","11"), selectmode="extended")
        f3_lst1.heading("#0", text="Select")
        f3_lst1.column("#0", width=1)
        f3_lst1.heading("1", text="Item")
        f3_lst1.column("1", width=10)
        f3_lst1.heading("2", text="Diâmetro min")
        f3_lst1.column("2", width=10)
        f3_lst1.heading("3", text="Diâmetro max")
        f3_lst1.column("3", width=10)
        f3_lst1.heading("4", text="Espessura")
        f3_lst1.column("4", width=10)
        f3_lst1.heading("5", text="Extremidade")
        f3_lst1.column("5", width=10)
        f3_lst1.heading("6", text="Fabricação")
        f3_lst1.column("6", width=10)
        f3_lst1.heading("7", text="Material")
        f3_lst1.column("7", width=10)
        f3_lst1.heading("8", text="Grau")
        f3_lst1.column("8", width=10)
        f3_lst1.heading("9", text="Notas")
        f3_lst1.column("9", width=10)
        f3_lst1.heading("10", text="Norma construtiva")
        f3_lst1.column("10", width=10)
        f3_lst1.heading("11", text="Norma material")
        f3_lst1.column("11", width=10)
        f3_lst1.place(relheight=1.0, relwidth=1.0, height=-70, x=20, y=20)
        f3_lst1.bind('<<TreeviewSelect>>', lambda select: mult_select())
        f3_sby1.config(command = f3_lst1.yview)
        f3_sbx1.config(command = f3_lst1.xview)
        f3_b1 = Button(frame3, text="Consult", command=consult, bg="orange")
        f3_b1.place(x=150, y=0)
        f3_b2 = Button(frame3, text="Delete selected", bg="orange")
        f3_b2.place(x=200, y=0)
        f3_cb1.get()
        frame3.mainloop()
    
    def edit_db():
        def consult():
            for i in f4_lst1.get_children():
                f4_lst1.delete(i)
            cursor.execute(f"""select desc_attrib, value_attrib, id_attrib_PK from spec_attrib_group inner join spec_attrib 
                           on spec_attrib_group.id_attrib_group_PK = spec_attrib.id_attrib_group_FK where spec_attrib_group.id_norm_FK = '{f4_cb6.get()}'""")
            db_spec = cursor.fetchall()
            if db_spec:
                dict_row = {y[0]:[(x[1], x[2]) for x in db_spec if x[0] == y[0]] for y in db_spec}
                f4_lst1["columns"] = tuple(dict_row.keys())
                f4_lst1.column("#0",width=10)
                for key in dict_row:
                    f4_lst1.column(key,width=10)
                    f4_lst1.heading(key,text=key)
                for i in range(len(dict_row[key])):
                    values = [dict_row[key][i][0] for key in dict_row]
                    text = [dict_row[key][i][1] for key in dict_row]
                    f4_lst1.insert("", "end", values=values, text=text)
        
        def add_spec():
            id_material = f4_cb2.get()
            desc_material = f4_cb3.get()
            id_norm_group = f4_cb4.get()
            desc_norm_group = f4_cb5.get()
            id_norm = f4_cb6.get()
            desc_norm = f4_cb7.get()
            if id_material != "" and desc_material != "-":
                cursor.execute("select * from spec_material where id_material_PK=?",id_material)
                if not cursor.fetchone():
                    cursor.execute(f"insert into spec_material(id_material_PK, desc_material) values ('{id_material}','{desc_material}')")
                    con.commit()
            if id_norm_group != "" and desc_norm_group != "-":
                cursor.execute("select * from spec_norm_group where id_norm_group_PK=?",id_norm_group)
                if not cursor.fetchone():
                    cursor.execute(f"insert into spec_norm_group(id_norm_group_PK, desc_norm_group, id_material_FK) values ('{id_norm_group}','{desc_norm_group}','{id_material}')")
                    con.commit()
            if id_norm != "" and desc_norm != "-":
                cursor.execute("select * from spec_norm where id_norm_PK=?",id_norm)
                if not cursor.fetchone():
                    cursor.execute(f"insert into spec_norm(id_norm_PK, desc_norm, id_norm_group_FK) values ('{id_norm}', '{desc_norm}','{id_norm_group}')")
                    con.commit()
            
            cursor.execute("select * from spec_norm where id_norm_PK=?",id_norm)
            if cursor.fetchone():
                file = askopenfilename()
                if file:
                    pd_wb = ExcelFile(file)
                    for title in pd_wb.sheet_names:
                        pd_sheet = pd_wb.parse(sheet_name=title)
                        for index, row in pd_sheet.iterrows():
                            cursor.execute(f"insert into spec_attrib_group(id_norm_FK) values ('{id_norm}')")
                            con.commit()
                            cursor.execute(f"select last_insert_id() from spec_attrib_group")
                            last_index = cursor.fetchone()[0]
                            for key in pd_sheet.keys():
                                cursor.execute(f"insert into spec_attrib(desc_attrib, value_attrib, id_attrib_group_FK) values ('{key}','{pd_sheet[key].iloc[index]}','{last_index}')")
                                con.commit()
                    consult()
        
        def id_material_event():
            cursor.execute("""select desc_material, id_norm_group_PK from spec_material inner join spec_norm_group 
                           on spec_material.id_material_PK = spec_norm_group.id_material_FK
                           where id_material_pk=?""",f4_cb2.get())
            db_spec = cursor.fetchall()
            if db_spec:
                f4_cb3.configure(values=["-"])
                f4_cb4.configure(values=["-"])
                f4_cb5.configure(values=["-"])
                f4_cb6.configure(values=["-"])
                f4_cb7.configure(values=["-"])
                f4_cb3.set(list({x[0] for x in db_spec})[0])
                f4_cb4.set("-")
                f4_cb5.set("-")
                f4_cb6.set("-")
                f4_cb7.set("-")
                f4_cb4.configure(values=list({x[1] for x in db_spec}))
        def id_norm_group_event():
            cursor.execute("""select desc_norm_group, id_norm_PK from spec_norm_group inner join spec_norm 
                           on spec_norm_group.id_norm_group_PK = spec_norm.id_norm_group_FK
                           where id_norm_group_pk=?""",f4_cb4.get())
            db_spec = cursor.fetchall()
            if db_spec:
                f4_cb5.configure(values=["-"])
                f4_cb6.configure(values=["-"])
                f4_cb7.configure(values=["-"])
                f4_cb5.set(list({x[0] for x in db_spec})[0])
                f4_cb6.set("-")
                f4_cb7.set("-")
                f4_cb6.configure(values=list({x[1] for x in db_spec}))
        def id_norm_event():
            cursor.execute("select desc_norm from spec_norm where id_norm_PK=?",f4_cb6.get())
            db_spec = cursor.fetchone()
            if db_spec:
                f4_cb7.configure(values=["-"])
                f4_cb7.set(db_spec[0])
                consult()
        
        def edit_select():
            text = []
            for item in f4_lst1.selection():
                text = f4_lst1.item(item, "text").split(" ")
            print(text)

        
        #GUI EditDB.
        frame4 = Toplevel()
        frame4.title("Edit db_spec")
        #
        f4_lf1 = LabelFrame(frame4, text="")
        f4_lf1.place(relheight=1.0, relwidth=1.0, x=0, y=100)
        f4_sby1 = Scrollbar(f4_lf1)
        f4_sby1.place(relheight=1.0, width=20, height=-120, x=0, y=20)
        f4_sbx1 = Scrollbar(f4_lf1, orient="horizontal")
        f4_sbx1.place(height=20, relwidth=1.0, x=0, y=0)
        f4_lst1 = ttk.Treeview(f4_lf1, yscrollcommand = f4_sby1.set, xscrollcommand = f4_sbx1.set, selectmode="extended")
        f4_lst1.place(relheight=1.0, relwidth=1.0, height=-120, x=20, y=20)
        f4_sby1.config(command = f4_lst1.yview)
        f4_sbx1.config(command = f4_lst1.xview)
        f4_lst1.heading("#0", text="ID")
        f4_lst1.bind('<<TreeviewSelect>>', lambda select: edit_select())
        #
        cursor.execute(f"select id_material_PK from spec_material")
        f4_lf2 = LabelFrame(frame4, text="")
        f4_lf2.place(height=50, relwidth=1.0, x=0, y=35)
        f4_b3 = Button(f4_lf2, text="Add norm file", command=add_spec, bg="orange", width=12)
        f4_b3.grid(row=0, column=0, sticky="EW")
        f4_cb2 = ttk.Combobox(f4_lf2, values=list({x[0] for x in cursor.fetchall()}))
        f4_cb2.grid(row=1, column=1, sticky="EW")
        f4_cb2.bind('<<ComboboxSelected>>', lambda event: id_material_event())
        f4_l1 = Label(f4_lf2, text="id_material")
        f4_l1.grid(row=0, column=1, sticky="EW")
        f4_cb3 = ttk.Combobox(f4_lf2, values=["-"])
        f4_cb3.grid(row=1, column=2, sticky="EW")
        f4_l2 = Label(f4_lf2, text="desc_material")
        f4_l2.grid(row=0, column=2, sticky="EW")
        f4_cb4 = ttk.Combobox(f4_lf2, values=["-"])
        f4_cb4.grid(row=1, column=3, sticky="EW")
        f4_cb4.bind('<<ComboboxSelected>>', lambda event: id_norm_group_event())
        f4_l3 = Label(f4_lf2, text="id_norm_group")
        f4_l3.grid(row=0, column=3, sticky="EW")
        f4_cb5 = ttk.Combobox(f4_lf2, values=["-"])
        f4_cb5.grid(row=1, column=4, sticky="EW")
        f4_l4 = Label(f4_lf2, text="desc_norm_group")
        f4_l4.grid(row=0, column=4, sticky="EW")
        f4_cb6 = ttk.Combobox(f4_lf2, values=["-"])
        f4_cb6.grid(row=1, column=5, sticky="EW")
        f4_cb6.bind('<<ComboboxSelected>>', lambda event: id_norm_event())
        f4_l5 = Label(f4_lf2, text="id_norm")
        f4_l5.grid(row=0, column=5, sticky="EW")
        f4_cb7 = ttk.Combobox(f4_lf2, values=["-"])
        f4_cb7.grid(row=1, column=6, sticky="EW")
        f4_l6 = Label(f4_lf2, text="desc_norm")
        f4_l6.grid(row=0, column=6, sticky="EW")
        f4_cb2.set("-")
        f4_cb3.set("-")
        f4_cb4.set("-")
        f4_cb5.set("-")
        f4_cb6.set("-")
        f4_cb7.set("-")
        for column in range(7):
            f4_lf2.grid_columnconfigure(column, weight=1)
        frame4.mainloop()
    
    #GUI SpecGenerator.
    root = Tk()
    root.title("A1 SPEC GENERATOR")
    root.resizable(False,False)
    bg1 = Canvas(root, bg="white", width=360, height=460)
    menubar = Menu(root)
    options = Menu(menubar, tearoff=0)
    options.add_command(label="New Spec", command=new_spec)
    options.add_command(label="Modify Spec", command=mod_spec)
    menubar.add_cascade(label="Options", menu=options)
    consult = Menu(menubar, tearoff=0)
    consult.add_command(label="Consult Spec", command=consult_spec)
    menubar.add_cascade(label="Consult", menu=consult)
    db_spec = Menu(menubar, tearoff=0)
    db_spec.add_command(label="Edit Db_spec", command=edit_db)
    menubar.add_cascade(label="Db_spec", menu=db_spec)
    root.config(menu=menubar)
    root_frame = LabelFrame(root, text="", width=360, height=460)
    root_frame.place(x=0, y=0)
    
    b1 = Button(root_frame, text="NOVA SPEC", bg="orange", command=new_spec,font=("Arial",14,"bold"))
    b1.place(width=220, height=40, x=65, y=60)

    b1 = Button(root_frame, text="MODIFICAR SPEC", bg="orange", command=mod_spec,font=("Arial",14,"bold"))
    b1.place(width=220, height=40, x=65, y=160)

    b1 = Button(root_frame, text="CONSULTAR SPEC", bg="orange", command=consult_spec,font=("Arial",14,"bold"))
    b1.place(width=220, height=40, x=65, y=260)

    b1 = Button(root_frame, text="EDITAR BD", bg="orange", command=edit_db,font=("Arial",14,"bold"))
    b1.place(width=220, height=40, x=65, y=360)

    
    # Fecha a malha da tela principal

    bg1.pack()
    root.mainloop()

#GUI login.
frame0 = Tk()
frame0.title("Login A1Spec")
frame0.resizable(False,False)
f0_l1 = Label(frame0, text="Senha")
f0_l1.pack(side="left")
f0_e1 = Entry(frame0, width=25)
f0_e1.pack(side="left")
f0_b1 = Button(frame0, text="Login A1SPEC", bg="orange", command=login_a1spec)
f0_b1.pack(side="left")
frame0.mainloop()