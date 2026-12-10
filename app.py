import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
import json, webbrowser, os
from decimal import Decimal, InvalidOperation
root=tk.Tk(); root.title('ZONA 88 HUB Community v0.1'); root.geometry('790x530'); root.minsize(560,420)
data=Path(os.getenv('LOCALAPPDATA',str(Path.home())))/'Zona88Community'; data.mkdir(parents=True,exist_ok=True)
config=data/'settings.json'
try: settings=json.loads(config.read_text(encoding='utf-8'))
except (OSError,ValueError): settings={}
style=ttk.Style(); style.theme_use('clam'); style.configure('TButton',padding=10); style.configure('Title.TLabel',font=('Segoe UI',22,'bold'),foreground='#174ea6'); style.configure('TLabel',font=('Segoe UI',11))
main=ttk.Frame(root,padding=24); main.pack(fill='both',expand=True)
name=tk.StringVar(value=settings.get('business','Mi centro de copiado'))
ttk.Label(main,text='ZONA 88 HUB',style='Title.TLabel').pack(anchor='w'); ttk.Label(main,textvariable=name).pack(anchor='w',pady=(0,15))
def window(title):
 w=tk.Toplevel(root); w.title(title); w.geometry('500x360'); f=ttk.Frame(w,padding=20); f.pack(fill='both',expand=True); return f

def quote():
 f=window('Cotizador'); vals=[]
 for label,default in [('Páginas','1'),('Copias','1'),('Precio por página (MXN)','1.00')]:
  ttk.Label(f,text=label).pack(anchor='w'); v=tk.StringVar(value=default); ttk.Entry(f,textvariable=v).pack(fill='x',pady=(0,8)); vals.append(v)
 out=tk.StringVar(value='Total: $0.00')
 def calc():
  try:
   p,c=int(vals[0].get()),int(vals[1].get()); price=Decimal(vals[2].get()); assert p>0 and c>0 and price.is_finite() and price>=0; out.set(f'Total: ${p*c*price:,.2f} MXN')
  except (ValueError,InvalidOperation,AssertionError): messagebox.showerror('Datos inválidos','Introduce cantidades positivas y un precio válido.')
 ttk.Button(f,text='Calcular',command=calc).pack(fill='x'); ttk.Label(f,textvariable=out,style='Title.TLabel').pack(pady=12)
def pdf():
 f=window('Herramientas PDF')
 def merge():
  try: from pypdf import PdfWriter
  except ImportError: return messagebox.showerror('Dependencia','Instala pypdf con pip install -r requirements.txt')
  files=filedialog.askopenfilenames(filetypes=[('PDF','*.pdf')]);
  if not files:return
  dest=filedialog.asksaveasfilename(defaultextension='.pdf',filetypes=[('PDF','*.pdf')]);
  if not dest:return
  if Path(dest).resolve() in [Path(x).resolve() for x in files]:return messagebox.showerror('Destino','Elige un archivo nuevo.')
  try:
   writer=PdfWriter()
   for x in files:writer.append(x)
   writer.write(dest); writer.close(); messagebox.showinfo('PDF','Archivo generado')
  except Exception as e:messagebox.showerror('Error',str(e))
 ttk.Label(f,text='Procesamiento local de documentos').pack(anchor='w',pady=10); ttk.Button(f,text='Unir archivos PDF',command=merge).pack(fill='x')
def setup():
 f=window('Configuración'); v=tk.StringVar(value=name.get()); ttk.Label(f,text='Nombre del establecimiento').pack(anchor='w'); ttk.Entry(f,textvariable=v).pack(fill='x')
 def save():
  name.set(v.get().strip() or 'Mi centro de copiado'); config.write_text(json.dumps({'business':name.get()},ensure_ascii=False),encoding='utf-8'); messagebox.showinfo('Configuración','Guardada localmente')
 ttk.Button(f,text='Guardar',command=save).pack(pady=15)
grid=ttk.Frame(main);grid.pack(fill='both',expand=True)
for i,(title,desc,fn) in enumerate([('Cotizador','Calcula precios de impresión',quote),('PDF Tools','Une documentos PDF',pdf),('Configuración','Personaliza tu negocio',setup),('Carpeta de datos','Configuración local',lambda:os.startfile(data) if os.name=='nt' else messagebox.showinfo('Datos',str(data))) ]):
 f=ttk.LabelFrame(grid,text=title,padding=15);f.grid(row=i//2,column=i%2,sticky='nsew',padx=6,pady=6);ttk.Label(f,text=desc,wraplength=260).pack(pady=8);ttk.Button(f,text='Abrir',command=fn).pack(fill='x')
for i in range(2):grid.columnconfigure(i,weight=1);grid.rowconfigure(i,weight=1)
ttk.Label(main,text='Community Edition · V0.1 Alpha · Sin conexión obligatoria').pack(anchor='w',pady=10)
root.mainloop()
