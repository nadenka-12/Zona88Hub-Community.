import tkinter as tk
from tkinter import ttk, filedialog as fd, messagebox as mb, simpledialog as sd
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
import os, json, sqlite3, datetime, shutil, zipfile, subprocess, sys
from PIL import Image, ImageOps, ImageStat
from pypdf import PdfReader, PdfWriter
import qrcode, psutil

DATA=Path(os.getenv("LOCALAPPDATA",str(Path.home())))/"Zona88Community"
DATA.mkdir(parents=True,exist_ok=True)
DB=DATA/"business.sqlite3"
CFG=DATA/"settings.json"
def db(): 
    c=sqlite3.connect(DB); c.execute("PRAGMA foreign_keys=ON"); return c
with db() as c:
    c.executescript("""CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY,name TEXT UNIQUE NOT NULL,price INTEGER NOT NULL CHECK(price>=0),stock INTEGER NOT NULL CHECK(stock>=0));
    CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY,created TEXT NOT NULL,product TEXT NOT NULL,qty INTEGER NOT NULL,total INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY,created TEXT NOT NULL,description TEXT NOT NULL,amount INTEGER NOT NULL);""")
try: settings=json.loads(CFG.read_text(encoding="utf-8"))
except (OSError,ValueError): settings={}
root=tk.Tk(); root.title("ZONA 88 HUB Community 0.2 Alpha"); root.geometry("1000x730"); root.minsize(690,580)
style=ttk.Style();style.theme_use("clam");style.configure("TButton",padding=9);style.configure("Title.TLabel",font=("Segoe UI",24,"bold"),foreground="#174ea6")
main=ttk.Frame(root,padding=20);main.pack(fill="both",expand=True)
business=tk.StringVar(value=settings.get("business","Mi centro de copiado"))
ttk.Label(main,text="ZONA 88 HUB",style="Title.TLabel").pack(anchor="w")
ttk.Label(main,textvariable=business).pack(anchor="w",pady=(0,12))
def safe(fn):
    def run():
        try: fn()
        except Exception as e: mb.showerror("Error",str(e))
    return run
def win(title):
    w=tk.Toplevel(root);w.title(title);w.geometry("620x520");f=ttk.Frame(w,padding=16);f.pack(fill="both",expand=True);return f
def btn(f,label,fn): ttk.Button(f,text=label,command=safe(fn)).pack(fill="x",pady=4)
def ask(label,default=None):
    v=sd.askstring("Datos",label,initialvalue=default)
    if v is None: raise ValueError("Operación cancelada")
    return v.strip()
def integer(label,minimum=1):
    v=sd.askinteger("Datos",label,minvalue=minimum)
    if v is None: raise ValueError("Operación cancelada")
    return v
def cents(s):
    n=Decimal(s)
    if not n.is_finite() or n<0:raise ValueError("Importe inválido")
    return int((n*100).quantize(Decimal("1"),rounding=ROUND_HALF_UP))
def money(n):return f"${n/100:,.2f}"
def output(ext):
    p=fd.asksaveasfilename(defaultextension=ext)
    return Path(p) if p else None
def distinct(dest,srcs):
    if dest and dest.resolve() in [Path(x).resolve() for x in srcs]:raise ValueError("Elige un archivo de salida distinto.")
def pdf_inputs():return fd.askopenfilenames(filetypes=[("PDF","*.pdf")])
def img_inputs():return fd.askopenfilenames(filetypes=[("Imágenes","*.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff")])
def img(path):
    with Image.open(path) as im:return ImageOps.exif_transpose(im).convert("RGB")
def quote():
    p=integer("Páginas");q=integer("Copias");v=cents(ask("Precio por página MXN","1.00"));mb.showinfo("Cotización",money(p*q*v))
def pdf():
    f=win("PDF Tools · Operaciones locales")
    ttk.Label(f,text="Editar PDFs puede invalidar firmas digitales.",wraplength=550).pack(anchor="w")
    def operate(mode):
        files=pdf_inputs()
        if not files:return
        dest=output(".pdf")
        if not dest:return
        distinct(dest,files);w=PdfWriter()
        if mode=="merge":
            for p in files:w.append(p)
        else:
            if len(files)!=1:raise ValueError("Selecciona un único PDF")
            r=PdfReader(files[0]); pages=list(r.pages)
            if mode=="extract":
                inds=[int(x.strip())-1 for x in ask("Páginas en orden, separadas por coma","1").split(",")]
                if any(i<0 or i>=len(pages) for i in inds):raise ValueError("Página fuera de rango")
                pages=[pages[i] for i in inds]
            for p in pages:
                if mode=="rotate":p.rotate(90)
                w.add_page(p)
            if mode=="compress":
                for p in w.pages:p.compress_content_streams()
        with dest.open("wb") as stream:w.write(stream)
        w.close();mb.showinfo("PDF",f"Guardado: {dest.name} · {dest.stat().st_size:,} bytes")
    for label,mode in [("Unir PDF","merge"),("Extraer / ordenar páginas","extract"),("Girar 90 grados","rotate"),("Comprimir flujos sin rasterizar","compress")]:btn(f,label,lambda m=mode:operate(m))
    btn(f,"Imágenes a PDF",images_pdf)
def images_pdf():
    files=img_inputs()
    if not files:return
    dest=output(".pdf")
    if not dest:return
    distinct(dest,files);ims=[img(x) for x in files]
    ims[0].save(dest,save_all=True,append_images=ims[1:],resolution=150)
    mb.showinfo("PDF","Documento generado")
def photo():
    files=img_inputs()
    if not files:return
    mm=integer("Ancho de foto en milímetros (ej. 30)");hh=integer("Alto en milímetros (ej. 40)");qty=integer("Cantidad")
    dpi=300;w,h=round(mm*dpi/25.4),round(hh*dpi/25.4);sheet=Image.new("RGB",(2550,3300),"white");margin=100;gap=30
    cols=(2550-2*margin+gap)//(w+gap);rows=(3300-2*margin+gap)//(h+gap)
    if cols<1 or rows<1 or qty>cols*rows:raise ValueError("La cantidad o tamaño no cabe en una hoja carta.")
    for i in range(qty):sheet.paste(ImageOps.fit(img(files[i%len(files)]),(w,h)),(margin+(i%cols)*(w+gap),margin+(i//cols)*(h+gap)))
    dest=output(".pdf")
    if dest:distinct(dest,files);sheet.save(dest,resolution=dpi);mb.showinfo("Foto Express","Hoja carta generada; imprime al 100%.")
def ink():
    files=img_inputs()
    if not files:return
    im=img(files[0]).convert("CMYK");vals=ImageStat.Stat(im).mean
    mb.showinfo("Cobertura aproximada","\n".join(f"{k}: {v/255*100:.1f}%" for k,v in zip("CMYK",vals))+"\nEstimación de imagen, no consumo real de tóner.")
def poster():
    files=img_inputs()
    if not files:return
    cols=integer("Hojas de ancho");rows=integer("Hojas de alto")
    if cols*rows>36:raise ValueError("Máximo 36 hojas por trabajo")
    w,h=1275,1650;im=ImageOps.contain(img(files[0]),(cols*w,rows*h));canvas=Image.new("RGB",(cols*w,rows*h),"white");canvas.paste(im,((canvas.width-im.width)//2,(canvas.height-im.height)//2));pages=[canvas.crop((x*w,y*h,(x+1)*w,(y+1)*h)) for y in range(rows) for x in range(cols)]
    dest=output(".pdf")
    if dest:distinct(dest,files);pages[0].save(dest,save_all=True,append_images=pages[1:],resolution=150);mb.showinfo("Póster","PDF carta generado. Considera márgenes de impresora al ensamblar.")
def editor():
    files=img_inputs()
    if not files:return
    im=img(files[0]);w=integer("Ancho en píxeles");h=integer("Alto en píxeles")
    if w*h>40000000:raise ValueError("Máximo 40 megapíxeles")
    mode=mb.askyesno("Ajuste","¿Recortar al centro para llenar el tamaño? No = conservar proporción.")
    result=ImageOps.fit(im,(w,h)) if mode else ImageOps.contain(im,(w,h));dest=output(".png")
    if dest:distinct(dest,files);result.save(dest)
def qr():
    s=ask("Texto o URL");dest=output(".png")
    if dest:qrcode.make(s).save(dest)
def table(f,headers):
    t=ttk.Treeview(f,columns=headers,show="headings",height=12)
    for h in headers:t.heading(h,text=h);t.column(h,width=110)
    t.pack(fill="both",expand=True);return t
def inventory():
    f=win("Inventario");t=table(f,("ID","Producto","Precio","Stock"))
    def refresh():
        t.delete(*t.get_children())
        with db() as c:
            for i,n,p,s in c.execute("SELECT * FROM products ORDER BY name"):t.insert("","end",values=(i,n,money(p),s))
    def add():
        n=ask("Producto");p=cents(ask("Precio MXN"));s=integer("Existencias",0)
        if not n:raise ValueError("Nombre requerido")
        with db() as c:c.execute("INSERT INTO products(name,price,stock) VALUES(?,?,?)",(n,p,s))
        refresh()
    def edit():
        sel=t.selection()
        if not sel:raise ValueError("Selecciona un producto")
        i=t.item(sel[0],"values")[0];p=cents(ask("Nuevo precio MXN"));s=integer("Existencias actuales",0)
        with db() as c:c.execute("UPDATE products SET price=?,stock=? WHERE id=?",(p,s,i))
        refresh()
    btn(f,"Agregar producto",add);btn(f,"Actualizar precio y stock",edit);refresh()
def pos():
    f=win("Punto de venta");t=table(f,("ID","Producto","Precio","Stock"))
    def refresh():
        t.delete(*t.get_children())
        with db() as c:
            for i,n,p,s in c.execute("SELECT * FROM products ORDER BY name"):t.insert("","end",values=(i,n,money(p),s))
    def sell():
        sel=t.selection()
        if not sel:raise ValueError("Selecciona un producto")
        i=t.item(sel[0],"values")[0];q=integer("Cantidad")
        with db() as c:
            c.execute("BEGIN IMMEDIATE");n,p,s=c.execute("SELECT name,price,stock FROM products WHERE id=?",(i,)).fetchone()
            if q>s:raise ValueError("Existencias insuficientes")
            if not mb.askyesno("Confirmar",f"{n} x {q} = {money(p*q)}"):return
            c.execute("UPDATE products SET stock=stock-? WHERE id=?",(q,i));cur=c.execute("INSERT INTO sales(created,product,qty,total) VALUES(?,?,?,?)",(datetime.datetime.now().isoformat(),n,q,p*q));sid=cur.lastrowid
        refresh();mb.showinfo("Venta registrada",f"Folio {sid} · {money(p*q)}")
    btn(f,"Registrar venta",sell);refresh()
def cash():
    f=win("Caja diaria");out=tk.StringVar();ttk.Label(f,textvariable=out,style="Title.TLabel",wraplength=550).pack(pady=15)
    def refresh():
        day=datetime.date.today().isoformat()+"%"
        with db() as c:
            s=c.execute("SELECT COALESCE(SUM(total),0) FROM sales WHERE created LIKE ?",(day,)).fetchone()[0];e=c.execute("SELECT COALESCE(SUM(amount),0) FROM expenses WHERE created LIKE ?",(day,)).fetchone()[0]
        out.set(f"Ventas: {money(s)}\nEgresos: {money(e)}\nFlujo neto: {money(s-e)}")
    def expense():
        n=ask("Concepto");p=cents(ask("Importe MXN"))
        with db() as c:c.execute("INSERT INTO expenses(created,description,amount) VALUES(?,?,?)",(datetime.datetime.now().isoformat(),n,p))
        refresh()
    btn(f,"Registrar egreso",expense);btn(f,"Actualizar",refresh);refresh()
def monitor():
    f=win("Monitor PC");v=tk.StringVar();ttk.Label(f,textvariable=v,style="Title.TLabel",wraplength=550).pack(pady=20)
    def refresh():
        if not f.winfo_exists():return
        d=shutil.disk_usage(DATA);v.set(f"CPU: {psutil.cpu_percent()}%\nRAM: {psutil.virtual_memory().percent}%\nDisco disponible: {d.free/1024**3:.1f} GiB");f.after(2000,refresh)
    refresh()
def backup():
    dest=output(".zip")
    if not dest:return
    distinct(dest,[DB,CFG])
    import tempfile,hashlib
    with tempfile.TemporaryDirectory() as tmp:
        snap=Path(tmp)/"business.sqlite3"
        with db() as c,sqlite3.connect(snap) as target:c.backup(target)
        part=dest.with_name(dest.name+".partial")
        with zipfile.ZipFile(part,"w",zipfile.ZIP_DEFLATED) as z:
            z.write(snap,snap.name)
            if CFG.exists():z.write(CFG,CFG.name)
        with zipfile.ZipFile(part) as z:
            if z.testzip():raise ValueError("Respaldo corrupto")
        part.replace(dest)
    mb.showinfo("Respaldo local","ZIP verificado. Contiene datos privados; guárdalo de forma segura. No está cifrado.")
def printers():
    if os.name!="nt":raise ValueError("Disponible en Windows")
    p=subprocess.run(["powershell","-NoProfile","-Command","Get-Printer | Select-Object Name,PrinterStatus | Format-Table -AutoSize"],capture_output=True,text=True,timeout=15)
    if p.returncode:raise RuntimeError("No se pudieron consultar impresoras")
    f=win("Impresoras");ttk.Label(f,text=p.stdout,wraplength=550).pack();btn(f,"Configuración de impresoras",lambda:os.startfile("ms-settings:printers"))
def scanner():
    f=win("Escáner · Importación multipágina");ttk.Label(f,text="Importa imágenes digitalizadas desde tu escáner. La captura directa WIA/TWAIN aún no está implementada.",wraplength=550).pack();btn(f,"Imágenes escaneadas a PDF",images_pdf)
def setup():
    n=ask("Nombre del negocio",business.get()) or "Mi centro de copiado";business.set(n);CFG.write_text(json.dumps({"business":n},ensure_ascii=False),encoding="utf-8")
mods=[("Cotizador","Precios de impresión",quote),("PDF Tools","Unir, extraer, girar, comprimir",pdf),("Foto Express","Fotos en hoja carta",photo),("Analizador de tinta","Cobertura CMYK estimada",ink),("Póster","PDF de varias hojas",poster),("Escáner","Importar imágenes a PDF",scanner),("Punto de venta","Ventas de un producto",pos),("Inventario","Existencias y precios",inventory),("Caja diaria","Ventas y egresos",cash),("Monitor PC","CPU, RAM y disco",monitor),("Backup Center","ZIP local verificado",backup),("Impresoras","Listado y configuración",printers),("Editor de imágenes","Recortar y redimensionar",editor),("Generador QR","Texto y enlaces",qr),("Configuración","Nombre de negocio",setup)]
grid=ttk.Frame(main);grid.pack(fill="both",expand=True)
for i,(title,desc,fn) in enumerate(mods):
    f=ttk.LabelFrame(grid,text=title,padding=8);f.grid(row=i//3,column=i%3,sticky="nsew",padx=4,pady=4);ttk.Label(f,text=desc,wraplength=220).pack();btn(f,"Abrir",fn)
for i in range(3):grid.columnconfigure(i,weight=1)
for i in range(5):grid.rowconfigure(i,weight=1)
ttk.Label(main,text="Community Edition · 0.2 Alpha · Datos locales").pack(anchor="w",pady=8)
root.mainloop()
