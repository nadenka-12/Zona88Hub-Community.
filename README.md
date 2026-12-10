# ZONA 88 HUB Community Edition

Aplicación comunitaria para centros de copiado. V0.1 Alpha: prototipo independiente, sin datos del negocio original.

## Ejecutar en Windows
Instala Python 3.11 o posterior con Tcl/Tk. Abre PowerShell en esta carpeta y ejecuta:

```powershell
py -m pip install -r requirements.txt
py app.py
```

## Funciones disponibles
- Cotizador por páginas, copias y precio unitario.
- Unión de PDF local (no conserva firmas digitales).
- Nombre del negocio configurable y persistente.

## Crear EXE (en Windows)
```powershell
py -m pip install pyinstaller
py -m PyInstaller --onefile --windowed --name Zona88Hub app.py
```
El ejecutable quedará en `dist`. No es un instalador firmado. Antes de distribuirlo, probar en Windows limpio y revisar dependencias.

## Pendientes
Foto Express, escáner, inventario, POS, póster, respaldos, instalador y pruebas de integración. No se han migrado los módulos privados existentes.

No publicar archivos de configuración, credenciales ni datos de clientes. Reportar errores sin adjuntar documentos privados.

Licencia prevista: Apache-2.0. Consulte el archivo LICENSE cuando esté disponible.
