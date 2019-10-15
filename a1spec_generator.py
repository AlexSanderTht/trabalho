# -*- coding: utf-8 -*-
"""
Created on Wed Jul 31 14:40:34 2019

@author: luiz.rocha
"""

#Importando Biblioteca

from tkinter import (Tk, Menu, Toplevel, Label, Button, Entry, Listbox, 
                     Scrollbar, Checkbutton, ttk, LabelFrame, Canvas, 
                     messagebox, IntVar, Frame)
from os import listdir, getcwd, startfile
from pandas import read_csv, DataFrame, ExcelFile
from pyodbc import connect
from tkinter.filedialog import askdirectory, askopenfilename
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side, Font, PatternFill
from openpyxl.utils import get_column_letter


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
    
    #
    cursor.execute("alter table spec_norm add teste varchar(255)")
    con.commit()
    #    
    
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
                    
                    #Mostrar no label.
                    l12.configure(text=f"Item {df['spec_tip'].iloc[0]} {df['spec_ncst'].iloc[0]} {df['spec_nmat'].iloc[0]} foi cadastrado com sucesso.", wraplength=230)

  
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
                pyxl_wb = load_workbook(getcwd()+"/Template_spec.xlsx")
                pyxl_sheet = pyxl_wb["SPEC"]
                m = 5
                tips = ["TJU", "MPA"]
                for tip in tips:
                    spec_tip = data[data["spec_tip"].str.contains(tip)]
                    for index, row in spec_tip.iterrows():
                        if tip == "TJU":
                            #Juntas.
                            pyxl_sheet.cell(row=m, column=1).value = "JUNTAS:"
                        elif tip == "MPA":
                            #Parafusos.
                            pyxl_sheet.cell(row=m, column=1).value = "PARAFUSOS:"
                        pyxl_sheet.cell(row=m, column=3).value = row["spec_mat"]+"-"+row["spec_nmat"]+"Gr-"+row["spec_gr"]+", "+row["spec_ncst"]+"-"+row["spec_sch"]
                        m+=1
                
                m = 9
                tips = ["TA|TB|TC|TL|TM|TN|TP|TR|TS|TT4|TTB|TTE|TTM|TTR|TTS", "TUN", "TF", "TTU"]
                for tip in tips:
                    spec_tip = data[data["spec_tip"].str.contains(tip)]
                    n=m
                    for index, row in spec_tip.iterrows():
                        if tip == "TA|TB|TC|TL|TM|TN|TP|TR|TS|TT4|TTB|TTE|TTM|TTR|TTS":
                            #Conexões.
                            pyxl_sheet.cell(row=m, column=1).value = "CONEXÕES"
                            col_f = "B"
                            pyxl_sheet.cell(row=m,column=1).alignment = Alignment(horizontal="center", vertical="center", textRotation=90)
                            pyxl_sheet.cell(row=m,column=1).border = Border(left=Side(style="thick"), right=Side(style="medium"), bottom=Side(style="thick"))
                        elif tip == "TUN":
                            #União.
                            pyxl_sheet.cell(row=m, column=1).value = "UNIÃO"
                            col_f = "B"
                            pyxl_sheet.cell(row=m,column=1).alignment = Alignment(horizontal="center", vertical="center")
                            pyxl_sheet.cell(row=m,column=1).border = Border(left=Side(style="thick"), right=Side(style="medium"), bottom=Side(style="thick"))
                        elif tip == "TF":
                            #Flanges.
                            pyxl_sheet.cell(row=m, column=1).value = "FLANGES"
                            pyxl_sheet.cell(row=m, column=2).value = row["spec_tip"].replace("TF","")
                            col_f = "A"
                            pyxl_sheet.cell(row=m,column=1).alignment = Alignment(horizontal="center", vertical="center", textRotation=90)
                            pyxl_sheet.cell(row=m,column=1).border = Border(left=Side(style="thick"), right=Side(style="medium"), bottom=Side(style="thick"))
                            pyxl_sheet.cell(row=m,column=2).border = Border(left=Side(style="medium"), right=Side(style="medium"), bottom=Side(style="hair"))
                        elif tip == "TTU":
                            #Tubos.
                            pyxl_sheet.cell(row=m, column=1).value = "TUBOS"
                            col_f = "B"
                            pyxl_sheet.cell(row=m,column=1).alignment = Alignment(horizontal="center", vertical="center", textRotation=90)
                            pyxl_sheet.cell(row=m,column=1).border = Border(left=Side(style="thick"), right=Side(style="medium"), bottom=Side(style="thick"))
                        
                        pyxl_sheet.cell(row=m, column=3).value = row["spec_dmin"]
                        pyxl_sheet.cell(row=m, column=5).value = row["spec_dmax"]
                        pyxl_sheet.cell(row=m, column=7).value = row["spec_sch"]
                        pyxl_sheet.cell(row=m, column=9).value =  row["spec_ext"]
                        pyxl_sheet.cell(row=m, column=12).value = row["spec_fab"]
                        pyxl_sheet.cell(row=m, column=15).value = row["spec_ncst"]
                        pyxl_sheet.cell(row=m, column=18).value = row["spec_mat"]+"-"+row["spec_nmat"]+"Gr-"+row["spec_gr"]
                        pyxl_sheet.cell(row=m, column=21).value = row["spec_adc"]
                        #Formatação.
                        pyxl_sheet.cell(row=m,column=1).font = Font(name="Arial Narrow", sz=10)
                        pyxl_sheet.cell(row=m,column=2).font = Font(name="Arial Narrow", sz=10)
                        for j in range(3, 22):
                            if j == 21:
                                pyxl_sheet.cell(row=m,column=j).border = Border(left=Side(style="medium"), right=Side(style="thick"), bottom=Side(style="hair"))
                            else:
                                pyxl_sheet.cell(row=m,column=j).border = Border(left=Side(style="medium"), right=Side(style="medium"), bottom=Side(style="hair"))
                            pyxl_sheet.cell(row=m,column=j).alignment = Alignment(horizontal="center", vertical="center")
                            pyxl_sheet.cell(row=m,column=j).font = Font(name="Arial Narrow", sz=10)
                        pyxl_sheet.merge_cells(f"C{m}:D{m}")
                        pyxl_sheet.merge_cells(f"E{m}:F{m}")
                        pyxl_sheet.merge_cells(f"G{m}:H{m}")
                        pyxl_sheet.merge_cells(f"I{m}:K{m}")
                        pyxl_sheet.merge_cells(f"L{m}:N{m}")
                        pyxl_sheet.merge_cells(f"O{m}:Q{m}")
                        pyxl_sheet.merge_cells(f"R{m}:T{m}")
                        m+=1 # Incrementa Linha
                    for j in range(2, 22):
                        if j == 21:
                            pyxl_sheet.cell(row=m-1,column=j).border = Border(left=Side(style="medium"), right=Side(style="thick"), bottom=Side(style="thick"))
                        else:
                            pyxl_sheet.cell(row=m-1,column=j).border = Border(left=Side(style="medium"), right=Side(style="medium"), bottom=Side(style="thick"))
                    pyxl_sheet.merge_cells(f"A{n}:{col_f}{m-1}")#merge m,n
                
                
                for i in range(2):
                    if i == 0:
                        pyxl_sheet.cell(row=m, column=1).value = "VÁLVULAS:"
                    elif i == 1:
                        pyxl_sheet.cell(row=m, column=1).value = "NOTAS:"
                    pyxl_sheet.cell(row=m,column=1).font = Font(name="Arial Narrow", sz=10)
                    pyxl_sheet.cell(row=m, column=1).border = Border(left=Side(style="thick"), bottom=Side(style="thick"))
                    pyxl_sheet.cell(row=m, column=1).alignment = Alignment(horizontal="left", vertical="center")
                    pyxl_sheet.merge_cells(f"A{m}:B{m}")#merge m,n
                    pyxl_sheet.cell(row=m, column=3).border = Border(right=Side(style="thick"), bottom=Side(style="thick"))
                    pyxl_sheet.cell(row=m, column=3).alignment = Alignment(horizontal="center", vertical="center")
                    pyxl_sheet.merge_cells(f"C{m}:U{m}")#merge m,n
                    m+=1
                    
                saveas = askdirectory()
                saveas = getcwd()
                #file= "teste_spec"
                pyxl_wb.save(f"{saveas}/{file}.xlsx")
                startfile(f"{saveas}/{file}.xlsx")
        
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
        l12 = Label(lf8, text="Item cadastrado", bg="orange")
        l12.place(x=120, y=0)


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
                consult_edit()
        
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
            frame2.destroy()
            edit_spec()
            consult_edit()
        
        #GUI ModSpec.
        frame2 = Toplevel()
        frame2.title("Modify Spec")
        frame2.resizable(False,False)
        frame2.focus_set()
        frame2.grab_set()
        c1_var = IntVar()
        f2_sby1 = Scrollbar(frame2)
        f2_sby1.pack(side="left")
        f2_sbx1 = Scrollbar(frame2, orient="horizontal")
        f2_sbx1.pack(side="bottom")
        f2_lst1 = Listbox(frame2, yscrollcommand = f2_sby1.set, xscrollcommand = f2_sbx1.set)
        f2_lst1.pack(side="left")
        f2_sby1.config(command = f2_lst1.yview)
        f2_sbx1.config(command = f2_lst1.xview)
        f2_c1 = Checkbutton(frame2, text="REV", variable=c1_var, onvalue=True, offvalue=False)
        f2_c1.pack(side="left")
        f2_lst1.delete(0, "end")
        for arq in listdir(getcwd()+"\spec_list"):
            f2_lst1.insert("end", arq.split(".")[0])
        f2_b1 = Button(frame2, text="Modify", bg="orange", command=close_mod)
        f2_b1.pack(side="left")
        frame2.mainloop()
    
    def consult_edit():
        nonlocal file
        nonlocal root2
        del_list = []
        def consult_spec():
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
                consult_spec()
            f3_b2.config(command=del_mut)
            for item in f3_lst1.selection():
                index, value = item, f3_lst1.item(item, "values")[:2]
            if value in del_list:
                del_list.remove(value)
                f3_lst1.item(index, text=" ")
            else:
                del_list.append(value)
                f3_lst1.item(index, text="X")
    
        def consult_db():
            nonlocal dict_row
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
                    consult_db()
        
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
                consult_db()
        
        def edit_select():
            nonlocal frame5
            nonlocal dict_row
            try:
                frame5.destroy()
            except:
                pass
            frame5 = Toplevel()
            frame5.title("Modify Row")
            frame5.resizable(False,False)
            frame5.focus_set()
            frame5.grab_set()
            
            id_list = []
            elem_list = []
            for item in f4_lst1.selection():
                id_list = f4_lst1.item(item, "text").split(" ")
            
            for keys in dict_row:
                lf = LabelFrame(frame5)
                lf.pack(side="bottom")
                l = Label(lf, text=keys)
                l.pack(side="right")
                e = Entry(lf)
                e.pack(side="left")
                elem_list.append((lf, e, l))
            b = Button(frame5, text="Update")
            b.pack(side="bottom")
            print(id_list)
            frame5.mainloop()
            
        #GUI NoteBook.
        try:
            root2.destroy()
        except:
            pass
        root2 = Tk()
        frame5 = []
        dict_row= []
        root2.title("Consult Spec/Edit DB_Spec")
        rt2_nb1 =  ttk.Notebook(root2)
        rt2_nb1.place(relwidth=1.0, relheight=1.0)
        frame3 = Frame(rt2_nb1)
        frame3.pack()
        rt2_nb1.add(frame3, text="Consult Spec")
        frame4 = Frame(rt2_nb1)
        frame4.pack()
        rt2_nb1.add(frame4, text="Edit DB_Spec")
        #GUI ConsultSpec.
        cursor.execute("select id_material_PK from spec_material")
        values = [x[0] for x in cursor.fetchall()]
        values.append("-")
        f3_cb1 = ttk.Combobox(frame3, values=values)
        f3_cb1.place(x=0, y=10)
        f3_cb1.bind('<<ComboboxSelected>>', lambda event: consult_spec())
        f3_lf1 = LabelFrame(frame3, text="")
        f3_lf1.place(relheight=1.0, relwidth=1.0, x=0, y=75)
        f3_sby1 = Scrollbar(f3_lf1)
        f3_sby1.place(relheight=1.0, width=20, height=-95, x=0, y=20)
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
        f3_lst1.place(relheight=1.0, relwidth=1.0, height=-95, x=20, y=20, width=-5)
        f3_lst1.bind('<<TreeviewSelect>>', lambda select: mult_select())
        f3_sby1.config(command = f3_lst1.yview)
        f3_sbx1.config(command = f3_lst1.xview)
        f3_b1 = Button(frame3, text="Consult", command=consult_spec, bg="orange")
        f3_b1.place(x=150, y=10)
        f3_b2 = Button(frame3, text="Delete selected", bg="orange")
        f3_b2.place(x=200, y=10)
        f3_cb1.get()
        
        #GUI EditDB.
        f4_lf1 = LabelFrame(frame4, text="")
        f4_lf1.place(relheight=1.0, relwidth=1.0, x=0, y=75)
        f4_sby1 = Scrollbar(f4_lf1)
        f4_sby1.place(relheight=1.0, width=20, height=-95, x=0, y=20)
        f4_sbx1 = Scrollbar(f4_lf1, orient="horizontal")
        f4_sbx1.place(height=20, relwidth=1.0, x=0, y=0)
        f4_lst1 = ttk.Treeview(f4_lf1, yscrollcommand = f4_sby1.set, xscrollcommand = f4_sbx1.set, selectmode="extended")
        f4_lst1.place(relheight=1.0, relwidth=1.0, height=-95, x=20, y=20, width=-5)
        f4_sby1.config(command = f4_lst1.yview)
        f4_sbx1.config(command = f4_lst1.xview)
        f4_lst1.heading("#0", text="ID")
        f4_lst1.bind('<<TreeviewSelect>>', lambda select: edit_select())
        cursor.execute(f"select id_material_PK from spec_material")
        f4_lf2 = LabelFrame(frame4, text="")
        f4_lf2.place(height=50, relwidth=1.0, x=0, y=10)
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
        
        root2.mainloop()
    
    #GUI SpecGenerator.
    root = Tk()
    root2 = []
    root.title("A1 SPEC GENERATOR")
    root.resizable(False,False)
    bg1 = Canvas(root, bg="white", width=360, height=460)
    menubar = Menu(root)
    options = Menu(menubar, tearoff=0)
    options.add_command(label="New Spec", command=new_spec)
    options.add_command(label="Modify Spec", command=mod_spec)
    menubar.add_cascade(label="Options", menu=options)
    consult = Menu(menubar, tearoff=0)
    consult.add_command(label="Consult Spec/Edit DB_Spec", command=consult_edit)
    menubar.add_cascade(label="Consult", menu=consult)
    root.config(menu=menubar)
    root_frame = LabelFrame(root, text="", width=360, height=460)
    root_frame.place(x=0, y=0)
    edit_spec()
    
    """
    b1 = Button(root_frame, text="NOVA SPEC", bg="orange", command=new_spec,font=("Arial",14,"bold"))
    b1.place(width=220, height=40, x=65, y=60)

    b1 = Button(root_frame, text="MODIFICAR SPEC", bg="orange", command=mod_spec,font=("Arial",14,"bold"))
    b1.place(width=220, height=40, x=65, y=160)

    b1 = Button(root_frame, text="CONSULTAR SPEC", bg="orange", command=consult_spec,font=("Arial",14,"bold"))
    b1.place(width=220, height=40, x=65, y=260)

    b1 = Button(root_frame, text="EDITAR BD", bg="orange", command=edit_db,font=("Arial",14,"bold"))
    b1.place(width=220, height=40, x=65, y=360)

    
    # Fecha a malha da tela principal
    """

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