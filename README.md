# ZONA 88 HUB Community

Versión 0.2 Alpha para Windows. Aplicación local independiente. No requiere servidor ni cuenta.

## Ejecutar
Python 3.11+ con Tkinter.
```powershell
py -m pip install -r requirements.txt
py community.py
```

## Compilar EXE
```powershell
py -m pip install pyinstaller
py -m PyInstaller --onefile --windowed --name Zona88Hub community.py
```

## Módulos
Cotizador, PDF (unión, extracción, giro, compresión de flujos, imágenes a PDF), Foto Express (hoja carta, sin eliminación de fondo), cobertura CMYK aproximada, póster, importación de escaneos, POS de un producto por venta, inventario, caja diaria (flujo neto, no utilidad contable), monitor PC, respaldo ZIP manual sin cifrar, listado de impresoras Windows, editor de imágenes, QR y configuración.

## Límites
Captura física WIA/TWAIN, impresión directa, tickets, respaldo automático, instalador firmado y pruebas de Windows pendientes. Compresión no garantiza reducción. Editar PDF puede invalidar firmas. Datos en LOCALAPPDATA/Zona88Community. No subir datos personales al repositorio. La edición anterior sigue en app.py.

Licencia Apache-2.0 prevista; pendiente revisar dependencias y publicar licencia.
