import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter.messagebox import showinfo,askquestion
from tkinter.scrolledtext import ScrolledText
import os
import mysql.connector
import configparser

BASES=[]
TABLAS=[]

class AdminDb:
    def __init__(self):
        self.ventana1=tk.Tk()
        self.ventana1.title("Administracion de Bases de Datos MySql")
        self.ventana1.geometry("1000x650")
        menubar1 = tk.Menu(self.ventana1,background="#352ADE")
        self.ventana1.config(menu=menubar1,background="#13104B")
        opciones1 = tk.Menu(menubar1,background="#352ADE")
        opciones1.add_command(label="Crear", command=self.abrirventanacrearBD,background="#352ADE")
        opciones1.add_command(label="Eliminar", command=self.ventanaborrarbd,background="#352ADE")
        menubar1.add_cascade(label="Base de Datos", menu=opciones1,background="#352ADE")        
        opciones2 = tk.Menu(menubar1,background="#352ADE")
        opciones2.add_command(label="Crear", command=self.ventanacreartabla,background="#352ADE")
        opciones2.add_command(label="Editar", command=self.ventantaeditartablas,background="#352ADE")
        opciones2.add_command(label="Eliminar", command=self.ventanaeliminartabla,background="#352ADE")
        menubar1.add_cascade(label="Tablas", menu=opciones2,background="#352ADE")    
        opciones3 = tk.Menu(menubar1,background="#352ADE")
        opciones3.add_command(label="Sql", command=self.ventanaSQL,background="#352ADE")
        opciones3.add_command(label="Importar", command=self.ventanaImport,background="#352ADE")
        opciones3.add_command(label="Exportar", command=self.exportarSQL,background="#352ADE")
        menubar1.add_cascade(label="Herramientas", menu=opciones3,background="#352ADE")
        opciones4 = tk.Menu(menubar1,background="#352ADE")
        opciones4.add_command(label="Editar", command=self.ventanaConfiguraciones,background="#352ADE")
        menubar1.add_cascade(label="Configuraciones", menu=opciones4,background="#352ADE")
        #COnexion al servidor
        labelSrv=ttk.Label(text="Servidor:",background="#352ADE")
        labelSrv.grid(column=0, row=0, padx=4, pady=4)
        self.ServerName=ttk.Entry()
        self.ServerName.insert(0,"localhost")
        self.ServerName.grid(column=1, row=0, padx=4, pady=4) 
        self.ServerName.bind('<KeyRelease>', self._on_config_change)
        self.ServerName.bind('<FocusOut>', self._on_config_change)
        
        labelUser=ttk.Label(text="Usuario:",background="#352ADE")
        labelUser.grid(column=2, row=0, padx=4, pady=4)
        self.UserName=ttk.Entry()
        self.UserName.insert(0,"root")
        self.UserName.grid(column=3, row=0, padx=4, pady=4)
        self.UserName.bind('<KeyRelease>', self._on_config_change)
        self.UserName.bind('<FocusOut>', self._on_config_change)
        
        labelPass=ttk.Label(text="Password:",background="#352ADE")
        labelPass.grid(column=4, row=0, padx=4, pady=4)
        self.PassName=ttk.Entry(show="*",background="#6C67D1")
        self.PassName.insert(0,"")
        self.PassName.grid(column=5, row=0, padx=4, pady=4)
        self.PassName.bind('<KeyRelease>', self._on_config_change)
        self.PassName.bind('<FocusOut>', self._on_config_change)
        
        labelPuerto=ttk.Label(text="Puerto:",background="#352ADE")
        labelPuerto.grid(column=6, row=0, padx=4, pady=4)
        self.PuertoName=ttk.Entry()
        self.PuertoName.insert(0,"3306")
        self.PuertoName.grid(column=7, row=0, padx=4, pady=4)
        self.PuertoName.bind('<KeyRelease>', self._on_config_change)
        self.PuertoName.bind('<FocusOut>', self._on_config_change)

        botonConn=ttk.Button(text="Conectar",command=self.ConectarServidor)
        botonConn.grid(column=8, row=0, padx=4, pady=4)

        self.labelStsServer=ttk.Label(text="",background="#13104B")
        self.labelStsServer.grid(column=9, row=0, padx=4, pady=4)

        labelBaseSel=ttk.Label(text="Base: ",background="#352ADE")
        labelBaseSel.grid(column=2, row=1, padx=4, pady=4)
        self.BaseSel=ttk.Entry()
        self.BaseSel.grid(column=3, row=1, padx=4, pady=4)

        labelTablaSel=ttk.Label(text="Tabla: ",background="#352ADE")
        labelTablaSel.grid(column=4, row=1, padx=4, pady=4)
        self.TablaSel=ttk.Entry()
        self.TablaSel.grid(column=5, row=1, padx=4, pady=4)

        #arbol de bases de datos
        self.TvBases = ttk.Treeview(self.ventana1,selectmode="browse",height="5")
        self.TvBases.place(x=0, y=60, width=200, height=600)
        self.TvBases.heading('#0', text='Bases', anchor='center')
        self.TvBases.column('#0', width=200, anchor='center', stretch=True)
        self.TvBases.bind('<<TreeviewSelect>>', self.base_selected)

        self.TvTablas= ttk.Treeview(self.ventana1, selectmode="browse",height="5")
        self.TvTablas.place(x=200, y=60, width=200, height=600)
        self.TvTablas.heading('#0', text='Tablas', anchor='center')
        self.TvTablas.column('#0', width=200, anchor='center', stretch=True)
        self.TvTablas.bind('<<TreeviewSelect>>', self.tabla_selected)
        
        columns = ("#1", "#2", "#3", "#4", "#5", "#6", "#7")  
        self.TvCampos= ttk.Treeview(self.ventana1,show="headings",height="5", columns=columns) 
        self.TvCampos.place(x=400, y=60, width=600, height=600) 
        self.TvCampos.heading('#1', text='P.Key', anchor='nw')  
        self.TvCampos.column('#1', width=60, anchor='nw', stretch=False)  
        self.TvCampos.heading('#2', text='Nombre', anchor='center')  
        self.TvCampos.column('#2', width=10, anchor='nw', stretch=True)  
        self.TvCampos.heading('#3', text='Tipo', anchor='center')  
        self.TvCampos.column('#3',width=10, anchor='nw', stretch=True)  
        self.TvCampos.heading('#4', text='Not NULL', anchor='center')  
        self.TvCampos.column('#4',width=10, anchor='nw', stretch=True)  
        self.TvCampos.heading('#5', text='Auto Inc', anchor='center')  
        self.TvCampos.column('#5',width=10, anchor='nw', stretch=True)  
        self.TvCampos.heading('#6', text='Flags', anchor='center')  
        self.TvCampos.column('#6', width=10, anchor='nw', stretch=True)  
        self.TvCampos.heading('#7', text='Default', anchor='center')  
        self.TvCampos.column('#7', width=10, anchor='nw', stretch=True)  
        #Scroll bars are set up below considering placement position(x&y) ,height and width of treeview widget  
        vsb= ttk.Scrollbar(self.ventana1, orient=tk.VERTICAL,command=self.TvCampos.yview)  
        vsb.place(x=400 + 660 + 1, y=310, height=180 + 20)  
        self.TvCampos.configure(yscroll=vsb.set)  
        #hsb = ttk.Scrollbar(self.ventana1, orient=tk.HORIZONTAL, command=self.TvCampos.xview)  
        #hsb.place(x=40 , y=310+200+1, width=620 + 20)  
        #self.TvCampos.configure(xscroll=hsb.set)  
        self.TvCampos.bind("<<TreeviewSelect>>", self.MostrarCampos)     
        
        self.cargar_config()
        self.ventana1.mainloop()
        
    def tabla_selected(self,event):
        for selected_item in self.TvTablas.selection():
            item = self.TvTablas.item(selected_item)
            record = item['values']   
        i=int(selected_item)
        self.TablaSel.delete(0, tk.END)
        self.TablaSel.insert(0,TABLAS[i]) 
        self.MostrarCampos(TABLAS[i])
    
    def base_selected(self,event):
        for selected_item in self.TvBases.selection():
            item = self.TvBases.item(selected_item)
            record = item['values']
        i=int(selected_item)
        self.BaseSel.delete(0, tk.END)
        self.BaseSel.insert(0,BASES[i]) 
        self.MostrarTablas(BASES[i])
    
    def MostrarTablas(self,base): 
        db_connection = mysql.connector.connect(host=self.ServerName.get(),  
        user=self.UserName.get(),  
        password=self.PassName.get(),
        port=int(self.PuertoName.get()))
        db_cursor = db_connection.cursor(buffered=True)
        if db_connection.is_connected() == False:  
            db_connection.connect() 

        if db_connection.is_connected() == True:
            self.labelStsServer['text']="Conectado"
        else:
            self.labelStsServer['text']="Sin Conexion"
        sql = "SHOW FULL TABLES FROM "+ self.BaseSel.get()
        db_cursor.execute(sql)
        total = db_cursor.rowcount
        rows = db_cursor.fetchall()
        self.TvTablas.delete(*self.TvTablas.get_children())
        k=0
        TABLAS.clear()
        for row in rows: 
            TABLAS.append(row[0])
            self.TvTablas.insert("", tk.END,iid=k, text=row[0]) 
            k=k+1
        i=0
        
        while i< len(TABLAS):
            print(TABLAS[i])
            i=i+1
    
    
    def MostrarCampos(self,tabla): 
        db_connection = mysql.connector.connect(host=self.ServerName.get(),  
        user=self.UserName.get(),  
        password=self.PassName.get(),
        port=int(self.PuertoName.get()))
        db_cursor = db_connection.cursor(buffered=True)
        if db_connection.is_connected() == False:  
            db_connection.connect() 

        if db_connection.is_connected() == True:
            self.labelStsServer['text']="Conectado"
        else:
            self.labelStsServer['text']="Sin Conexion"
        sql = "SHOW FULL COLUMNS FROM "+ self.TablaSel.get() + " FROM " +  self.BaseSel.get()
        db_cursor.execute(sql)
        total = db_cursor.rowcount
        rows = db_cursor.fetchall()
        self.TvCampos.delete(*self.TvCampos.get_children())
        k=0
        for row in rows: 
            key = row[4]
            Nombre = row[0]
            tipo = row[1]
            nulo = row[3]
            default = row[6]
            otro = row[5]
            
            self.TvCampos.insert("", 'end', text=Nombre, values=(key, Nombre, tipo, nulo, default, otro)) 
            k=k+1
        i=0
        
        while i< len(TABLAS):
            print(TABLAS[i])
            i=i+1
    
    def ConectarServidor(self):
        
        self.labelStsServer=ttk.Label(text="",background="#6C67D1")
        self.labelStsServer.grid(column=9, row=0, padx=4, pady=4)
        db_connection = mysql.connector.connect(host=self.ServerName.get(),  
        user=self.UserName.get(),  
        password=self.PassName.get(),
        port=int(self.PuertoName.get()))
        db_cursor = db_connection.cursor(buffered=True)
        if db_connection.is_connected() == False:  
            db_connection.connect() 

        if db_connection.is_connected() == True:
            self.labelStsServer['text']="Conectado"
        else:
            self.labelStsServer['text']="Sin Conexion"

        sql = "SHOW DATABASES"  
        db_cursor.execute(sql)
        total = db_cursor.rowcount
        rows = db_cursor.fetchall()
        self.TvBases.delete(*self.TvBases.get_children())
        k=0
        BASES.clear()
        for row in rows: 
            BASES.append(row[0])
            self.TvBases.insert("", tk.END,iid=k,text=row[0]) 
            k=k+1
        i=0
        
        while i< len(BASES):
            print(BASES[i])
            i=i+1
    
    def abrirventanacrearBD(self):
        nuevaVentana = tk.Toplevel(self.ventana1,background="#352ADE")
        nuevaVentana.title("Crear base de datos")
        nuevaVentana.geometry("350x70")
        labelnombrebd =ttk.Label(nuevaVentana,text="Nombre:",background="#6C67D1")
        labelnombrebd.grid(column=0, row=0, padx=8, pady=8)
        nombreBD=ttk.Entry(nuevaVentana,width=40,background="#6C67D1")
        nombreBD.insert(0,"")
        nombreBD.grid(column=2, row=0, padx=8, pady=4)
        def crearbasededatos():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca un nombre",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get(),
            port=int(self.PuertoName.get()))
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            try:
                nuevaBaseDeDatos = "CREATE DATABASE " + str(nombreBD.get())
                db_cursor.execute(nuevaBaseDeDatos)
                db_connection.commit()
                sql = "SHOW DATABASES"  
                db_cursor.execute(sql)
                total = db_cursor.rowcount
                rows = db_cursor.fetchall()
                self.TvBases.delete(*self.TvBases.get_children())
                k=0
                BASES.clear()
                for row in rows: 
                    BASES.append(row[0])
                    self.TvBases.insert("", tk.END,iid=k,text=row[0]) 
                    k=k+1
                i=0
                while i< len(BASES):
                    print(BASES[i])
                    i=i+1
                nuevaVentana.destroy()
                nuevaVentana.update()
            except mysql.connector.Error as err:
                    showinfo("Error","La base de datos ya existe, intente de nuevo",parent=nuevaVentana)
                    return
        botoncrear = ttk.Button(nuevaVentana,text="Crear",command=crearbasededatos)
        botoncrear.grid(column=2, row=1, padx=8,pady=4)

    def ventanaborrarbd(self):
        nuevaVentana = tk.Toplevel(self.ventana1,background="#352ADE")
        nuevaVentana.title("Eliminar base de datos")
        labelnombrebd =ttk.Label(nuevaVentana,text="Nombre:",background="#6C67D1")
        labelnombrebd.grid(column=0, row=0, padx=8, pady=8)
        nombreBD=ttk.Entry(nuevaVentana,width=40)
        nombreBD.insert(0,self.BaseSel.get())
        nombreBD.grid(column=2, row=0, padx=8, pady=4)
        def borrarbasededatos():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca un nombre",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get(),
            port=int(self.PuertoName.get()))
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            checkifexists = "SHOW DATABASES LIKE " + "'" + nombreBD.get() + "'" + ";" 
            db_cursor.execute(checkifexists)
    
            if db_cursor.fetchone() == None:
                showinfo("Info","No existe esa base de datos",parent=nuevaVentana)
                return
            else:
                MsgWarning = askquestion('Borrar','¿Desea borrar esta base de datos?')
                if MsgWarning == 'yes':
                    deletedatabase = "DROP DATABASE " + nombreBD.get() + ";"
                    db_cursor.execute(deletedatabase)
                    db_connection.commit()
                    sql = "SHOW DATABASES"  
                    db_cursor.execute(sql)
                    total = db_cursor.rowcount
                    rows = db_cursor.fetchall()
                    self.TvBases.delete(*self.TvBases.get_children())
                    k=0
                    BASES.clear()
                    for row in rows: 
                        BASES.append(row[0])
                        self.TvBases.insert("", tk.END,iid=k,text=row[0]) 
                        k=k+1
                    i=0
                    
                    while i< len(BASES):
                        print(BASES[i])
                        i=i+1
                    self.TvTablas.delete(*self.TvTablas.get_children())
                    nuevaVentana.destroy()
                    nuevaVentana.update()
                else:
                    return        
        botonborrar = ttk.Button(nuevaVentana,text="Borrar",command=borrarbasededatos)
        botonborrar.grid(column=2, row=1, padx=8,pady=4)
    def ventanacreartabla(self):
        nuevaVentana = tk.Toplevel(self.ventana1,background="#352ADE")
        nuevaVentana.title("Crear tabla")
        labelnombrebd =ttk.Label(nuevaVentana,text="Nombre BD:",background="#6C67D1")
        labelnombrebd.grid(column=0, row=0, padx=8, pady=8)
        nombreBD=ttk.Entry(nuevaVentana,width=40)
        nombreBD.insert(0,self.BaseSel.get())
        nombreBD.grid(column=2, row=0, padx=8, pady=4)
        labelnombretable =ttk.Label(nuevaVentana,text="Nombre Tabla:",background="#6C67D1")
        labelnombretable.grid(column=0, row=2, padx=8, pady=8)
        nombretable=ttk.Entry(nuevaVentana,width=40)
        nombretable.insert(0,"")
        nombretable.grid(column=2, row=2, padx=8, pady=4)
        labelcontenidotabla = ttk.Label(nuevaVentana,text="Contenido ():",background="#6C67D1")
        labelcontenidotabla.grid(column=0, row=3,padx=8,pady=8)
        contenidotabla = ScrolledText(nuevaVentana,width=30,height=15,background="#6C67D1")
        contenidotabla.grid(column=2,row=3,padx=8,pady=4)
        def crearTabla():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca una base de datos",parent=nuevaVentana)
                return
            if nombretable.get() == "":
                showinfo("Info","Introduzca un nombre para la tabla",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get(),
            port=int(self.PuertoName.get()))
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            checkifexists = "SHOW DATABASES LIKE " + "'" + nombreBD.get() + "'" + ";" 
            db_cursor.execute(checkifexists)
    
            if db_cursor.fetchone() == None:
                showinfo("Info","No existe esa base de datos",parent=nuevaVentana)
                return
            else:
                usarBD = "use " + nombreBD.get() + ";"
                db_cursor.execute(usarBD)
                try:
                    content = "(" + contenidotabla.get('1.0', 'end-1c') + ")"
                    creartabla = "CREATE TABLE " + nombretable.get() + content + ";"
                    db_cursor.execute(creartabla)
                    db_connection.commit()
                    sql = "SHOW TABLES"  
                    db_cursor.execute(sql)
                    total = db_cursor.rowcount
                    rows = db_cursor.fetchall()
                    self.TvTablas.delete(*self.TvTablas.get_children())
                    k=0
                    TABLAS.clear()
                    for row in rows: 
                        TABLAS.append(row[0])
                        self.TvTablas.insert("", tk.END,iid=k,text=row[0]) 
                        k=k+1
                    i=0
        
                    while i< len(TABLAS):
                        print(TABLAS[i])
                        i=i+1
                    nuevaVentana.destroy()
                    nuevaVentana.update()
                except mysql.connector.Error as err:
                    showinfo("Error","Datos ingresados incorrectamente/Ya existe la tabla, intente de nuevo",parent=nuevaVentana)
                    return
        botonsubir = ttk.Button(nuevaVentana, text="Crear",command=crearTabla)
        botonsubir.grid(column=2,row=4,padx=8,pady=4)

    def ventantaeditartablas(self):
        nuevaVentana = tk.Toplevel(self.ventana1,background="#352ADE")
        nuevaVentana.title("Editar tabla")
        labelnombrebd =ttk.Label(nuevaVentana,text="Nombre BD:",background="#6C67D1")
        labelnombrebd.grid(column=0, row=0, padx=8, pady=8)
        nombreBD=ttk.Entry(nuevaVentana,width=40)
        nombreBD.insert(0,self.BaseSel.get())
        nombreBD.grid(column=2, row=0, padx=8, pady=4)
        labelnombretable =ttk.Label(nuevaVentana,text="Nombre Tabla:",background="#6C67D1")
        labelnombretable.grid(column=0, row=2, padx=8, pady=8)
        nombretable=ttk.Entry(nuevaVentana,width=40)
        nombretable.insert(0,self.TablaSel.get())
        nombretable.grid(column=2, row=2, padx=8, pady=4)
        labeltitcambiarnombre = ttk.Label(nuevaVentana,text="Cambiar nombre de la tabla",background="#6C67D1")
        labeltitcambiarnombre.grid(column=2, row=3,padx=8,pady=4)
        labelcambiarnombre = ttk.Label(nuevaVentana,text="Nuevo Nombre:",background="#6C67D1")
        labelcambiarnombre.grid(column=0, row=4,padx=8,pady=4)
        nuevonombre = ttk.Entry(nuevaVentana, width=40)
        nuevonombre.grid(column=2,row=4,padx=8,pady=4)
        def cambiarnombredetabla():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca una base de datos",parent=nuevaVentana)
                return
            if nombretable.get() == "":
                showinfo("Info","Introduzca un nombre para la tabla",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get(),
            port=int(self.PuertoName.get()))
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            checkifexists = "SHOW DATABASES LIKE " + "'" + nombreBD.get() + "'" + ";" 
            db_cursor.execute(checkifexists)
    
            if db_cursor.fetchone() == None:
                showinfo("Info","No existe esa base de datos",parent=nuevaVentana)
                return
            else:
                usarBD = "use " + nombreBD.get() + ";"
                db_cursor.execute(usarBD)
                try:
                    cambiarnombre = "ALTER TABLE " + nombretable.get() + " RENAME TO " + nuevonombre.get() + ";"
                    db_cursor.execute(cambiarnombre)
                    db_connection.commit()
                    sql = "SHOW TABLES"  
                    db_cursor.execute(sql)
                    total = db_cursor.rowcount
                    rows = db_cursor.fetchall()
                    self.TvTablas.delete(*self.TvTablas.get_children())
                    k=0
                    TABLAS.clear()
                    for row in rows: 
                        TABLAS.append(row[0])
                        self.TvTablas.insert("", tk.END,iid=k,text=row[0]) 
                        k=k+1
                    i=0
        
                    while i< len(TABLAS):
                        print(TABLAS[i])
                        i=i+1
                except mysql.connector.Error as err:
                    showinfo("Error","Tabla inexistente, dato ingresado incorrectamente, intente de nuevo",parent=nuevaVentana)
                    return
        
        labeltitagregarcolumna = ttk.Label(nuevaVentana,text="Agregar Columna",background="#6C67D1")
        labeltitagregarcolumna.grid(column=2,row=5,padx=8,pady=4)
        labelnuevacolumna = ttk.Label(nuevaVentana,text="Columna:",background="#6C67D1")
        labelnuevacolumna.grid(column=0,row=6,padx=8,pady=4)
        nombredelacolumna = ttk.Entry(nuevaVentana, width=15)
        nombredelacolumna.insert(0,"nombre")
        nombredelacolumna.grid(column=2,row=6,padx=0,pady=4)
        contenidocolumna = ScrolledText(nuevaVentana,width=25,height=2,background="#6C67D1")
        contenidocolumna.grid(column=3,row=6,padx=8,pady=4)
        def agregarcolumna():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca una base de datos",parent=nuevaVentana)
                return
            if nombretable.get() == "":
                showinfo("Info","Introduzca un nombre para la tabla",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get(),
            port=int(self.PuertoName.get()))
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            checkifexists = "SHOW DATABASES LIKE " + "'" + nombreBD.get() + "'" + ";" 
            db_cursor.execute(checkifexists)
    
            if db_cursor.fetchone() == None:
                showinfo("Info","No existe esa base de datos",parent=nuevaVentana)
                return
            else:
                usarBD = "use " + nombreBD.get() + ";"
                db_cursor.execute(usarBD)
                try:
                    agregarcolumna = "ALTER TABLE " + nombretable.get() + " ADD " + nombredelacolumna.get() + " " + contenidocolumna.get('1.0','end-1c') + ";"
                    db_cursor.execute(agregarcolumna)
                    db_connection.commit()
                    sql = "SHOW FULL COLUMNS FROM "+ self.TablaSel.get() + " FROM " +  self.BaseSel.get()
                    db_cursor.execute(sql)
                    total = db_cursor.rowcount
                    rows = db_cursor.fetchall()
                    self.TvCampos.delete(*self.TvCampos.get_children())
                    k=0
                    for row in rows: 
                        key = row[4]
                        Nombre = row[0]
                        tipo = row[1]
                        nulo = row[3]
                        default = row[6]
                        otro = row[5]
            
                        self.TvCampos.insert("", 'end', text=Nombre, values=(key, Nombre, tipo, nulo, default, otro)) 
                        k=k+1
                    i=0
        
                    while i< len(TABLAS):
                        print(TABLAS[i])
                        i=i+1
                except mysql.connector.Error as err:
                    showinfo("Error","Tabla inexistente, datos ingresado incorrectamente, intente de nuevo",parent=nuevaVentana)
                    return
        labeltitmodifcolumna = ttk.Label(nuevaVentana,text="Modificar columna",background="#6C67D1")
        labeltitmodifcolumna.grid(column=2,row=7,padx=8,pady=4)
        labelmodifcolumna = ttk.Label(nuevaVentana,text="Columna:",background="#6C67D1")
        labelmodifcolumna.grid(column=0,row=8,padx=8,pady=4)
        nombremodcolumna = ttk.Entry(nuevaVentana, width=15)
        nombremodcolumna.insert(0,"nombre")
        nombremodcolumna.grid(column=2,row=8,padx=0,pady=4)
        contenidomodcolumna = ScrolledText(nuevaVentana,width=25,height=2,background="#6C67D1")
        contenidomodcolumna.grid(column=3,row=8,padx=8,pady=4)
        def modificarcolumna():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca una base de datos",parent=nuevaVentana)
                return
            if nombretable.get() == "":
                showinfo("Info","Introduzca un nombre para la tabla",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get())
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            checkifexists = "SHOW DATABASES LIKE " + "'" + nombreBD.get() + "'" + ";" 
            db_cursor.execute(checkifexists)
    
            if db_cursor.fetchone() == None:
                showinfo("Info","No existe esa base de datos",parent=nuevaVentana)
                return
            else:
                usarBD = "use " + nombreBD.get() + ";"
                db_cursor.execute(usarBD)
                try:
                    alterarcolumna = "ALTER TABLE " + nombretable.get() + " MODIFY " + nombremodcolumna.get() + " " +  contenidomodcolumna.get('1.0','end-1c') + ";"
                    db_cursor.execute(alterarcolumna)
                    db_connection.commit()
                    sql = "SHOW FULL COLUMNS FROM "+ self.TablaSel.get() + " FROM " +  self.BaseSel.get()
                    db_cursor.execute(sql)
                    total = db_cursor.rowcount
                    rows = db_cursor.fetchall()
                    self.TvCampos.delete(*self.TvCampos.get_children())
                    k=0
                    for row in rows: 
                        key = row[4]
                        Nombre = row[0]
                        tipo = row[1]
                        nulo = row[3]
                        default = row[6]
                        otro = row[5]
            
                        self.TvCampos.insert("", 'end', text=Nombre, values=(key, Nombre, tipo, nulo, default, otro)) 
                        k=k+1
                    i=0
        
                    while i< len(TABLAS):
                        print(TABLAS[i])
                        i=i+1
                except mysql.connector.Error as err:
                    showinfo("Error","Tabla inexistente, datos ingresado incorrectamente, intente de nuevo",parent=nuevaVentana)
                    return
        labeltiteliminarcolumna = ttk.Label(nuevaVentana,text="Borrar columna",background="#6C67D1")
        labeltiteliminarcolumna.grid(column=2,row=9,padx=8,pady=4)
        labeleliminarcolumna = ttk.Label(nuevaVentana,text="Columna:",background="#6C67D1")
        labeleliminarcolumna.grid(column=0,row=10,padx=8,pady=4)
        nombreelimcolumna = ttk.Entry(nuevaVentana,width=15)
        nombreelimcolumna.insert(0,"nombre")
        nombreelimcolumna.grid(column=2,row=10,padx=0,pady=4)
        def borrarcolumna():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca una base de datos",parent=nuevaVentana)
                return
            if nombretable.get() == "":
                showinfo("Info","Introduzca un nombre para la tabla",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get())
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            checkifexists = "SHOW DATABASES LIKE " + "'" + nombreBD.get() + "'" + ";" 
            db_cursor.execute(checkifexists)
    
            if db_cursor.fetchone() == None:
                showinfo("Info","No existe esa base de datos",parent=nuevaVentana)
                return
            else:
                usarBD = "use " + nombreBD.get() + ";"
                db_cursor.execute(usarBD)
                try:
                    borrarlacolumna = "ALTER TABLE " + nombretable.get() + " DROP COLUMN " + nombreelimcolumna.get() + ";"
                    db_cursor.execute(borrarlacolumna)
                    db_connection.commit()
                    sql = "SHOW FULL COLUMNS FROM "+ self.TablaSel.get() + " FROM " +  self.BaseSel.get()
                    db_cursor.execute(sql)
                    total = db_cursor.rowcount
                    rows = db_cursor.fetchall()
                    self.TvCampos.delete(*self.TvCampos.get_children())
                    k=0
                    for row in rows: 
                        key = row[4]
                        Nombre = row[0]
                        tipo = row[1]
                        nulo = row[3]
                        default = row[6]
                        otro = row[5]
            
                        self.TvCampos.insert("", 'end', text=Nombre, values=(key, Nombre, tipo, nulo, default, otro)) 
                        k=k+1
                    i=0
        
                    while i< len(TABLAS):
                        print(TABLAS[i])
                        i=i+1
                except mysql.connector.Error as err:
                    showinfo("Error","Tabla inexistente, Columna no existe, intente de nuevo",parent=nuevaVentana)
                    return
        labeltitrencolumna = ttk.Label(nuevaVentana,text="Renombrar columna",background="#6C67D1")
        labeltitrencolumna.grid(column=2,row=11,padx=8,pady=4)
        labelrencolumna = ttk.Label(nuevaVentana,text="Columna:",background="#6C67D1")
        labelrencolumna.grid(column=0,row=12,padx=8,pady=4)
        nombrerencolumna = ttk.Entry(nuevaVentana, width=15)
        nombrerencolumna.insert(0,"nombre")
        nombrerencolumna.grid(column=2,row=12,padx=0,pady=4)
        contenidorencolumna = ScrolledText(nuevaVentana,width=25,height=2,background="#6C67D1")
        contenidorencolumna.grid(column=3,row=12,padx=8,pady=4)
        def renombrarcolumna():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca una base de datos",parent=nuevaVentana)
                return
            if nombretable.get() == "":
                showinfo("Info","Introduzca un nombre para la tabla",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get())
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            checkifexists = "SHOW DATABASES LIKE " + "'" + nombreBD.get() + "'" + ";" 
            db_cursor.execute(checkifexists)
    
            if db_cursor.fetchone() == None:
                showinfo("Info","No existe esa base de datos",parent=nuevaVentana)
                return
            else:
                usarBD = "use " + nombreBD.get() + ";"
                db_cursor.execute(usarBD)
                try:
                    renombrarcolumna = "ALTER TABLE " + nombretable.get() + " CHANGE COLUMN " + nombrerencolumna.get() + " " +  contenidorencolumna.get('1.0','end-1c') + ";"
                    db_cursor.execute(renombrarcolumna)
                    db_connection.commit()
                    sql = "SHOW FULL COLUMNS FROM "+ self.TablaSel.get() + " FROM " +  self.BaseSel.get()
                    db_cursor.execute(sql)
                    total = db_cursor.rowcount
                    rows = db_cursor.fetchall()
                    self.TvCampos.delete(*self.TvCampos.get_children())
                    k=0
                    for row in rows: 
                        key = row[4]
                        Nombre = row[0]
                        tipo = row[1]
                        nulo = row[3]
                        default = row[6]
                        otro = row[5]
            
                        self.TvCampos.insert("", 'end', text=Nombre, values=(key, Nombre, tipo, nulo, default, otro)) 
                        k=k+1
                    i=0
        
                    while i< len(TABLAS):
                        print(TABLAS[i])
                        i=i+1
                except mysql.connector.Error as err:
                    showinfo("Error","Tabla inexistente, datos ingresados incorrectamente, intente de nuevo",parent=nuevaVentana)
                    return

        aplicarnuevonombre = ttk.Button(nuevaVentana,text="Cambiar",command=cambiarnombredetabla)
        aplicarnuevonombre.grid(column=4,row=4,padx=8,pady=4)
        
        aplicarcolumna = ttk.Button(nuevaVentana,text="Agregar",command=agregarcolumna)
        aplicarcolumna.grid(column=4,row=6,padx=8,pady=4)
        
        aplicarmodcolumna = ttk.Button(nuevaVentana,text="Modificar",command=modificarcolumna)
        aplicarmodcolumna.grid(column=4,row=8,padx=8,pady=4)

        eliminarcolumna = ttk.Button(nuevaVentana,text="Eliminar",command=borrarcolumna)
        eliminarcolumna.grid(column=4,row=10,padx=8,pady=4)

        renombrarcolumna = ttk.Button(nuevaVentana,text="Renombrar",command=renombrarcolumna)
        renombrarcolumna.grid(column=4,row=12,padx=8,pady=4)
        
    def ventanaeliminartabla(self):
        nuevaVentana = tk.Toplevel(self.ventana1,background="#352ADE")
        nuevaVentana.title("Eliminar tabla")
        labelnombrebd =ttk.Label(nuevaVentana,text="Nombre BD:",background="#6C67D1")
        labelnombrebd.grid(column=0, row=0, padx=8, pady=8)
        nombreBD=ttk.Entry(nuevaVentana,width=40)
        nombreBD.insert(0,self.BaseSel.get())
        nombreBD.grid(column=2, row=0, padx=8, pady=4)
        labelnombretable =ttk.Label(nuevaVentana,text="Nombre Tabla:",background="#6C67D1")
        labelnombretable.grid(column=0, row=2, padx=8, pady=8)
        nombretable=ttk.Entry(nuevaVentana,width=40)
        nombretable.insert(0,self.TablaSel.get())
        nombretable.grid(column=2, row=2, padx=8, pady=4)
        def eliminartabla():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca una base de datos",parent=nuevaVentana)
                return
            if nombretable.get() == "":
                showinfo("Info","Introduzca un nombre para la tabla",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get())
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            checkifexists = "SHOW DATABASES LIKE " + "'" + nombreBD.get() + "'" + ";" 
            db_cursor.execute(checkifexists)
    
            if db_cursor.fetchone() == None:
                showinfo("Info","No existe esa base de datos",parent=nuevaVentana)
                return
            else:
                usarBD = "use " + nombreBD.get() + ";"
                db_cursor.execute(usarBD)
                try:
                    eliminartabla = "DROP TABLE " + nombretable.get()
                    db_cursor.execute(eliminartabla)
                    db_connection.commit()
                    self.TvCampos.delete(*self.TvCampos.get_children())
                    sql = "SHOW TABLES"  
                    db_cursor.execute(sql)
                    total = db_cursor.rowcount
                    rows = db_cursor.fetchall()
                    self.TvTablas.delete(*self.TvTablas.get_children())
                    k=0
                    TABLAS.clear()
                    for row in rows: 
                        TABLAS.append(row[0])
                        self.TvTablas.insert("", tk.END,iid=k,text=row[0]) 
                        k=k+1
                    i=0
                    self.TablaSel.delete(0,tk.END)
                    nuevaVentana.destroy()
                    nuevaVentana.update()
                except mysql.connector.Error as err:
                    showinfo("Error","Tabla inexistente, Columna no existe, intente de nuevo",parent=nuevaVentana)
                    return
        eliminartablaboton = ttk.Button(nuevaVentana,text="Eliminar",command=eliminartabla)
        eliminartablaboton.grid(column=2,row=3,padx=8,pady=4)

    def ventanaSQL(self):
        nuevaVentana = tk.Toplevel(self.ventana1,background="#352ADE")
        nuevaVentana.title("SQL")
        labelnombrebd =ttk.Label(nuevaVentana,text="Nombre BD:",background="#6C67D1")
        labelnombrebd.grid(column=0, row=0, padx=8, pady=8)
        nombreBD=ttk.Entry(nuevaVentana,width=40)
        nombreBD.insert(0,self.BaseSel.get())
        nombreBD.grid(column=2, row=0, padx=8, pady=4)
        titlabelsql = ttk.Label(nuevaVentana,text="Iniciar una pregunta SQL desde el select",background="#6C67D1")
        titlabelsql.grid(column=2,row=1,padx=8,pady=4)
        labelsql =ttk.Label(nuevaVentana,text="SQL:",background="#6C67D1")
        labelsql.grid(column=1, row=2, padx=8, pady=8)
        sql = ScrolledText(nuevaVentana,width=30,height=15,background="#6C67D1")
        sql.grid(column=2,row=2,padx=8,pady=4)
        def hacerQuery():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca una base de datos",parent=nuevaVentana)
                return
            db_connection = mysql.connector.connect(host=self.ServerName.get(),  
            user=self.UserName.get(),  
            password=self.PassName.get(),
            port=int(self.PuertoName.get()))
            db_cursor = db_connection.cursor(buffered=True)
            if db_connection.is_connected() == False:  
                db_connection.connect()
            checkifexists = "SHOW DATABASES LIKE " + "'" + nombreBD.get() + "'" + ";" 
            db_cursor.execute(checkifexists)
    
            if db_cursor.fetchone() == None:
                showinfo("Info","No existe esa base de datos",parent=nuevaVentana)
                return
            else:
                usarBD = "use " + nombreBD.get() + ";"
                db_cursor.execute(usarBD)
                try:
                    query = sql.get('1.0','end-1c').strip()
                    if not query.upper().startswith(('SELECT', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 'ALTER', 'SHOW')):
                        query = "SELECT " + query
                    db_cursor.execute(query)
                    
                    # Verificar si es una consulta SELECT
                    if query.upper().startswith('SELECT'):
                        headers = db_cursor.description
                        resultado = db_cursor.fetchall()
                        
                        # Crear ventana personalizada para mostrar resultados
                        ventanaResultados = tk.Toplevel(self.ventana1, background="#13104B")
                        ventanaResultados.title("Resultados de la Consulta SQL")
                        ventanaResultados.geometry("1000x600")
                        
                        # Título con estilo
                        tituloResultados = ttk.Label(ventanaResultados, text="Resultados de la Consulta", 
                                                     background="#352ADE", foreground="white", font=("Arial", 12, "bold"))
                        tituloResultados.grid(column=0, row=0, columnspan=2, sticky='ew', padx=5, pady=5)
                        
                        # Crear Treeview para mostrar resultados
                        cols = []
                        if headers:
                            for x in headers:
                                cols.append(x[0])
                        
                        # Crear columnas dinámicas
                        column_ids = ["#" + str(i) for i in range(len(cols))]
                        
                        tree = ttk.Treeview(ventanaResultados, show="headings", height=25, columns=column_ids)
                        
                        # Configurar encabezados
                        for i, col in enumerate(cols):
                            tree.heading(column_ids[i], text=col, anchor='center')
                            tree.column(column_ids[i], width=150, anchor='center', stretch=True)
                        
                        # Insertar datos
                        for row in resultado:
                            tree.insert("", 'end', values=row)
                        
                        # Scrollbar vertical
                        vsb = ttk.Scrollbar(ventanaResultados, orient=tk.VERTICAL, command=tree.yview)
                        tree.configure(yscroll=vsb.set)
                        
                        # Scrollbar horizontal
                        hsb = ttk.Scrollbar(ventanaResultados, orient=tk.HORIZONTAL, command=tree.xview)
                        tree.configure(xscroll=hsb.set)
                        
                        # Posicionar elementos
                        tree.grid(column=0, row=1, sticky='nsew', padx=5, pady=5)
                        vsb.grid(column=1, row=1, sticky='ns')
                        hsb.grid(column=0, row=2, sticky='ew')
                        
                        # Configurar grid para que se expanda
                        ventanaResultados.grid_columnconfigure(0, weight=1)
                        ventanaResultados.grid_rowconfigure(1, weight=1)
                        
                        # Botón para cerrar
                        botonCerrar = ttk.Button(ventanaResultados, text="Cerrar", command=ventanaResultados.destroy)
                        botonCerrar.grid(column=0, row=3, pady=10)
                    else:
                        # Para consultas que no son SELECT (INSERT, UPDATE, DELETE, etc.)
                        db_connection.commit()
                        afectadas = db_cursor.rowcount
                        showinfo("Éxito", f"Consulta ejecutada correctamente.\nFilas afectadas: {afectadas}", parent=nuevaVentana)
                    
                except mysql.connector.Error as err:
                    showinfo("Error",err,parent=nuevaVentana)
                    return
            
        iniciarpregunta = ttk.Button(nuevaVentana,text="Preguntar",command=hacerQuery)
        iniciarpregunta.grid(column=2,row=3,padx=8,pady=4)

    def ventanaImport(self):
        nuevaVentana = tk.Toplevel(self.ventana1,background="#352ADE")
        nuevaVentana.title("SQL")
        labelnombrebd =ttk.Label(nuevaVentana,text="Nombre BD:",background="#6C67D1")
        labelnombrebd.grid(column=0, row=0, padx=8, pady=8)
        nombreBD=ttk.Entry(nuevaVentana,width=40)
        nombreBD.insert(0,self.BaseSel.get())
        nombreBD.grid(column=2, row=0, padx=8, pady=4)
        labelpath = ttk.Label(nuevaVentana,text="Directorio:",background="#6C67D1")
        labelpath.grid(column=0,row=1,padx=8,pady=8)
        patharchivo = ttk.Entry(nuevaVentana,width=40)
        patharchivo.insert(0,"")
        patharchivo.grid(column=2,row=1,padx=8,pady=8)
        def getfile():
            path=filedialog.askopenfilename(initialdir="/", title="Select file",filetypes=[("Structured Query Language", ".sql")],parent=nuevaVentana)
            path= path.replace("\\","//")
            patharchivo.delete(0,tk.END)
            patharchivo.insert(0,path)
        path = tk.StringVar()
        def ingresarsql():
            if nombreBD.get() == "":
                showinfo("Info","Introduzca una base de datos",parent=nuevaVentana)
                return
            variable = "C:/xampp/mysql/bin/mysql -u " + self.UserName.get() + self.PassName.get() + " " + nombreBD.get() + " < " + patharchivo.get()
            os.system(variable)
            nuevaVentana.destroy()
            nuevaVentana.update()
        buscararchivo = ttk.Button(nuevaVentana,text="Buscar .sql",command=getfile)
        buscararchivo.grid(column=2,row=2,padx=8,pady=4)
        ingresar = ttk.Button(nuevaVentana,text="Ingresar .sql",command=ingresarsql)
        ingresar.grid(column=2,row=3,padx=8,pady=4)

    def exportarSQL(self):
        nuevaVentana = tk.Toplevel(self.ventana1,background="#352ADE")
        nuevaVentana.title("SQL")
        labelnombrebd =ttk.Label(nuevaVentana,text="Nombre BD:",background="#6C67D1")
        labelnombrebd.grid(column=0, row=0, padx=8, pady=8)
        nombreBD=ttk.Entry(nuevaVentana,width=40)
        nombreBD.insert(0,self.BaseSel.get())
        nombreBD.grid(column=2, row=0, padx=8, pady=4)
        labelcarpeta = ttk.Label(nuevaVentana,text="Directorio:",background="#6C67D1")
        labelcarpeta.grid(column=0, row=1,padx=8,pady=8)
        carpeta=ttk.Entry(nuevaVentana,width=40)
        carpeta.insert(0,"")
        carpeta.grid(column=2, row=1, padx=8, pady=4)
        def askdirectorio():
            path=filedialog.askdirectory(parent=nuevaVentana)
            path= path.replace("/",str("\\"))
            carpeta.delete(0,tk.END)
            carpeta.insert(0,path)
        path = tk.StringVar()
        def exportfile():
            variable = "C:/xampp/mysql/bin/mysqldump -u " + self.UserName.get() + self.PassName.get() + " " + nombreBD.get() + " > " + "\"" + carpeta.get() + "\\" + "\"" + nombreBD.get() + ".sql"
            os.system(variable)
            texto = "Se creo el archivo en el directorio: " + carpeta.get()
            showinfo("SQL creado",texto,parent=nuevaVentana)
        creararchivo = ttk.Button(nuevaVentana,text="Exportar .sql",command=exportfile)
        creararchivo.grid(column=2,row=3,padx=8,pady=4)
        botondirectorio = ttk.Button(nuevaVentana,text="Buscar directorio",command=askdirectorio)
        botondirectorio.grid(column=2,row=2,padx=8,pady=4)
    def ventanagrande(self):
        self.ventana1.geometry("1024x800")
    def obtener_ruta_config(self):
        return os.path.join(os.path.dirname(__file__), "config.txt")
    def cargar_config(self):
        cfg = configparser.ConfigParser()
        p = self.obtener_ruta_config()
        if os.path.exists(p):
            cfg.read(p, encoding="utf-8")
            s = cfg.get("mysql","server",fallback=self.ServerName.get())
            u = cfg.get("mysql","user",fallback=self.UserName.get())
            pw = cfg.get("mysql","password",fallback=self.PassName.get())
            pr = cfg.get("mysql","port",fallback=self.PuertoName.get())
            self.ServerName.delete(0, tk.END)
            self.ServerName.insert(0, s)
            self.UserName.delete(0, tk.END)
            self.UserName.insert(0, u)
            self.PassName.delete(0, tk.END)
            self.PassName.insert(0, pw)
            self.PuertoName.delete(0, tk.END)
            self.PuertoName.insert(0, pr)
        else:
            self.guardar_config()
    def guardar_config(self, server=None, user=None, password=None, port=None):
        cfg = configparser.ConfigParser()
        cfg["mysql"] = {
            "server": server if server is not None else self.ServerName.get(),
            "user": user if user is not None else self.UserName.get(),
            "password": password if password is not None else self.PassName.get(),
            "port": str(port if port is not None else self.PuertoName.get())
        }
        with open(self.obtener_ruta_config(), "w", encoding="utf-8") as f:
            cfg.write(f)
    def ventanaConfiguraciones(self):
        v = tk.Toplevel(self.ventana1,background="#352ADE")
        v.title("Configuraciones")
        ttk.Label(v,text="Servidor:",background="#6C67D1").grid(column=0,row=0,padx=8,pady=8)
        e_srv = ttk.Entry(v,width=30)
        e_srv.insert(0,self.ServerName.get())
        e_srv.grid(column=1,row=0,padx=8,pady=4)
        ttk.Label(v,text="Usuario:",background="#6C67D1").grid(column=0,row=1,padx=8,pady=8)
        e_usr = ttk.Entry(v,width=30)
        e_usr.insert(0,self.UserName.get())
        e_usr.grid(column=1,row=1,padx=8,pady=4)
        ttk.Label(v,text="Password:",background="#6C67D1").grid(column=0,row=2,padx=8,pady=8)
        e_pwd = ttk.Entry(v,show="*",width=30,background="#6C67D1")
        e_pwd.insert(0,self.PassName.get())
        e_pwd.grid(column=1,row=2,padx=8,pady=4)
        ttk.Label(v,text="Puerto:",background="#6C67D1").grid(column=0,row=3,padx=8,pady=8)
        e_prt = ttk.Entry(v,width=30)
        e_prt.insert(0,self.PuertoName.get())
        e_prt.grid(column=1,row=3,padx=8,pady=4)
        def guardar():
            self.ServerName.delete(0,tk.END)
            self.ServerName.insert(0,e_srv.get())
            self.UserName.delete(0,tk.END)
            self.UserName.insert(0,e_usr.get())
            self.PassName.delete(0,tk.END)
            self.PassName.insert(0,e_pwd.get())
            self.PuertoName.delete(0,tk.END)
            self.PuertoName.insert(0,e_prt.get())
            self.guardar_config(e_srv.get(), e_usr.get(), e_pwd.get(), e_prt.get())
            showinfo("Info","Configuraciones guardadas",parent=v)
            v.destroy()
        ttk.Button(v,text="Guardar",command=guardar).grid(column=1,row=4,padx=8,pady=8)
    def _on_config_change(self, event=None):
        try:
            self.guardar_config()
        except Exception:
            pass

AdminDb1=AdminDb()
