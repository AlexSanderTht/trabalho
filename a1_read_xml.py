# -*- coding: utf-8 -*-
"""
Created on Wed Jun  9 14:36:29 2021

@author: marcelo.filho
"""

# Importing the required libraries
import xml.etree.ElementTree as Xet
import pandas as pd
  
cols = ["name", "phone", "email", "date", "country"]
rows = []
file = 'U:/Compilado Reports Tubulacao/MAPA-2019-Aug-1-Relatorio_Status_Civ_Steel_Equi_Tub.xml'

  
# Parsing the XML file
parser = Xet.XMLParser(encoding="UTF-32")
xmlparse = Xet.parse(file, parser=parser)
xmlparse = Xet.parse(file, parser=ET.XMLParser(encoding='iso-8859-5'))

with open(file,'r') as f:
    ef = Xet.fromstring(f.read())

root = xmlparse.getroot()
for i in root:
    name = i.find("name").text
    phone = i.find("phone").text
    email = i.find("email").text
    date = i.find("date").text
    country = i.find("country").text
  
    rows.append({"name": name,
                 "phone": phone,
                 "email": email,
                 "date": date,
                 "country": country})
  
df = pd.DataFrame(rows, columns=cols)
  
# Writing dataframe to csv
df.to_csv('output.csv')