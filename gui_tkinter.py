#Introduction to Tkinter
'''Tkinter is a GUI package in Python that runs on the TCL module
TCL = Tool Command Language. It is a programming language for interpreting GUI Commands. It is built in C.
TK = Toolkit. It provides the actual functionality we see in Tkinter
ttk = Themed Tkinter. It helpes us create OS specific widgets on tkinter

STEPS IN GUI design:
1. Import Tkinter as tk
2. Create the main window
3. Add widgets and functionalities
4. Call the mainloop function'''

import tkinter as tk

# root = tk.Tk()
# root.title('Hello Tkinter!') # This adds a title to our gui
# root.mainloop()
# Adding modules on Tkinter
'''Other modules used in Tkinter includes:
1. ttk
2. colourchooser
3. commondialog
4.filedialog
5.simpledialog
6.font
7.messageboxes
8.Scroll text
9.Tutle'''

#Using the Colour chooser

from tkinter import *
# from tkinter import ttk
# import tkinter.colorchooser as tkc


'''Using pack geometry managers'''
#Adding widgets to A window
# from tkinter import * #It means that we are importing everyhing
# root = Tk() #There is no need to add tk which is the alias
# root.title("Frames")
# frame1 = Frame(root,bg = "skyblue") #This can accept a number of arguments, we want it to be inside the windows called root
# frame1.pack(side = LEFT,fill = BOTH)
# frame2 = Frame(root,bg = "#ffbf00",bd = 100) #We use frame methods to organize widgets in our window
# frame2.pack(side = RIGHT)
# b1 = Button(root,text = "Button1",bg = "green",fg = "hotpink",activeforeground = "purple") 
# b1.pack()
# b2 = Button(frame1, text = "Button2",bg = "red",fg = "blue",activeforeground= "brown")
# b2.pack()
# b3 = Button(frame2, text = "Button3", bg = "brown",fg = "pink")
# b3.pack()



#root.mainloop()  #call the mainloop,the mainloop keeps running on the window

# root = tk.Tk()
# root.title('Back Ground Colour Changer')
# def colour_changer():
#     colours = tkc.askcolor()
#     root.configure(bg = colours[1])

# ttk.Button(root,text = 'Pick Colour',command = )
# root.mainloop()


'''Using grid managers'''
# from tkinter import *
# root = Tk()
# root.title("Grid managers")
# b1 = Button(root,text = "Button1",bg = "pink", fg= 'pink',height = 2,width = 10, activebackground = "blue", cursor = "hand2")
# b1.grid(row =0,column = 0, padx = 2)
# b2 = Button(root, text = "Button2",bg = "Skyblue", fg= 'pink', height = 2,width = 12, activeforeground = "yellow",cursor = "hand2")
# b2.grid(row = 0,column = 1,padx = 4)
# b3 = Button(root,text = "Button3",bg = "gold",fg = "green",height = 2,width = 14, activeforeground = "blue",cursor = "hand1")
# b3.grid(row = 0,column = 2,padx = 6)
# root.mainloop()


'''Using place geometry managers'''

# from tkinter import *
# root = Tk()
# root.title("Place")
# root.geometry('400x400')
# b1 = Button(root,text = "exit",bg = "yellow",activebackground = "green",command = root.destroy)
# b1.place(x =50,y =10 ) #root.destroy is used to destroy the button
# b2 = Button(root,text = "Button2",bg = "purple",activebackground = "skyblue")
# b2.place(x = 50,y = 60)
# root.mainloop()

'''Using label widgets'''
#We use the label widget to write text in GUI,check how to add icons
# from tkinter import *
# root = Tk()
# root.title('label widgets')
# Label1 = Label(root,text = "Multiplication table",bg = "brown",activebackground = "green",font = "Arial 14 italic", bd = 50,relief = SUNKEN)
# Label1.pack()

# root.mainloop()

'''menu widgets is used to build dropdown menus'''
'''Using menu widgets''' #config will allow us to add other stuff to the window which we are creating
# from tkinter import *  #config is like cooking to accept everything that will be added to the window
# root = Tk()
# root.title('Menu widgets')
# menu = Menu(root)
# root.config(menu = Menu)


'''using label'''
from tkinter import *
root = Tk()

icon = PhotoImage(file = "it_python.png")
root.iconphoto(False,icon)
#Display image in a label
icon_label = Label(root,image=icon)
icon_label.pack()
# Add window icon(.ico file)
# root.iconphoto("myicon.ico")
w = Label(root,text = 'GeeksForGeeks.org!')
w.pack()
root.mainloop()


# from tkinter import *
# master = Tk()
# Label(master,text = 'First Name').grid(row=0)
# Label(master, text = 'Last Name').grid(row=1)
# e1 = Entry(master)
# e2 = Entry(master)
# e1.grid(row = 0,column = 1)
# e2.grid(row = 1,column = 1)
# mainloop()







