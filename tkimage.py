# -*- coding: utf-8 -*-
"""
Created on Wed Nov 27 17:22:26 2019

@author: luiz.rocha
"""

from tkinter import Tk, Label, PhotoImage, Scrollbar, Canvas, LabelFrame, Radiobutton, StringVar, Button, ttk
from PIL import Image, ImageTk
from os import getcwd
from numpy import array, zeros, maximum, minimum
from matplotlib.pyplot import imshow


def switch_color():
    color = sel.get()
    img2 = zeros((img.shape[0], img.shape[1], 3)).astype("float64")
    if color == "RGB":
        img2[:,:,0] = img[:,:,3]+img[:,:,0]-img[:,:,1]
        img2[:,:,1] = img[:,:,3]-img[:,:,0]+img[:,:,1]
        img2[:,:,2] = img[:,:,3]-img[:,:,0]-img[:,:,1]
    elif color == "New":
        img2[:,:,0] = img[:,:,3]+img[:,:,0]-img[:,:,1]
        img2[:,:,1] = img[:,:,3]+img[:,:,0]+img[:,:,1]
        img2[:,:,2] = img[:,:,3]+img[:,:,0]-img[:,:,1]
    elif color == "Old":
        img2[:,:,0] = img[:,:,3]+img[:,:,0]+img[:,:,1]
        img2[:,:,1] = img[:,:,3]-img[:,:,0]+img[:,:,1]
        img2[:,:,2] = img[:,:,3]-img[:,:,0]+img[:,:,1]
    elif color == "Cmt":
        img2[:,:,0] = img[:,:,3]-img[:,:,2]
        img2[:,:,1] = img[:,:,3]-img[:,:,2]
        img2[:,:,2] = img[:,:,3]+img[:,:,2]
    img2 = maximum(img2, 0)
    img2 = minimum(img2, 255)
    img2 = img2.astype("uint8")
    img2 = Image.fromarray(img2)
    photo = ImageTk.PhotoImage(img2)
    l1.config(image=photo)
    l1.image = photo
    l1.update()


file = "U:/Programas/Testes/TKinter/abc.jpg"
img = array(Image.open(file))
#img = img.resize((int(img.size[0]/2), int(img.size[1]/2)))
root = Tk()
root.resizable(False,False)
bg = Canvas(root, width=1010, height= 800)
sel = StringVar()
lf1 = LabelFrame(root, text="Select")
lf1.place(x=5, y=0, width=1000, height=50)
r0 = Radiobutton(lf1, text="RGB", anchor="nw",variable=sel, value="RGB")
r0.place(height=20,x=0,y=0)
r1 = Radiobutton(lf1, text="Inserido", anchor="nw",variable=sel, value="New")
r1.place(height=20,x=50,y=0)
r2 = Radiobutton(lf1, text="Removido", anchor="nw",variable=sel, value="Old")
r2.place(height=20,x=120,y=0)
r3 = Radiobutton(lf1, text="Comentado", anchor="nw",variable=sel, value="Cmt")
r3.place(height=20,x=200,y=0)
b0 = Button(lf1, text="Switch Color", command=switch_color)
b0.place(width=100, height=25, x=300, y=0)

lf2 = LabelFrame(root, text="Image")
lf2.place(x=5, y=50, width=1000, height=750)


container = ttk.Frame(lf2)
canvas = Canvas(container, width=1000, height=750)
scrollbary = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
scrollbarx = ttk.Scrollbar(container, orient="horizontal", command=canvas.xview)
scrollable_frame = ttk.Frame(canvas)

scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)

canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

canvas.configure(yscrollcommand=scrollbary.set, xscrollcommand=scrollbarx.set)

l1 = ttk.Label(scrollable_frame, text="Sample scrolling label")

container.pack()
scrollbarx.pack(side="bottom", fill="x")
scrollbary.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)
l1.pack(side="left", fill="both")

bg.pack()
root.mainloop()

"""
text = 'Hello'
font = ImageFont.truetype("arial.ttf", 40)
img = Image.new('L', (len(text)*20, 40))
d = ImageDraw.Draw(img)
d.text((0, 0), text, fill=255, font=font, align='center')
img = array(img)
img.show()