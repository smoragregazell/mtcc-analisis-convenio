#!/usr/bin/env python3
"""
Script simple para explorar la estructura completa del proyecto Analisis_convenio
"""

import os
from pathlib import Path

def explorar_proyecto(directorio=".", mostrar_contenido=True, guardar_reporte=False):
    """
    Explora completamente un directorio y muestra toda su estructura y contenido
    
    Args:
        directorio (str): Directorio a explorar
        mostrar_contenido (bool): Si mostrar el contenido de los archivos
        guardar_reporte (bool): Si guardar el reporte en un archivo
    """
    
    # Directorios y archivos a ignorar
    ignorar_dirs = {'.git', '__pycache__', '.venv', 'node_modules', '.pytest_cache'}
    ignorar_archivos = {'.DS_Store', 'Thumbs.db'}
    
    def es_ignorado(path):
        return path.name in ignorar_dirs or path.name in ignorar_archivos
    
    def obtener_tipo_archivo(archivo):
        extension = archivo.suffix.lower()
        tipos = {
            '.py': 'Python',
            '.md': 'Markdown', 
            '.yaml': 'YAML',
            '.yml': 'YAML',
            '.csv': 'CSV',
            '.txt': 'Texto',
            '.json': 'JSON',
            '.xml': 'XML',
            '.html': 'HTML',
            '.css': 'CSS',
            '.js': 'JavaScript',
            '.sql': 'SQL'
        }
        return tipos.get(extension, 'Otro')
    
    def leer_contenido(archivo):
        try:
            # Verificar tamaño (límite de 1MB)
            if archivo.stat().st_size > 1024 * 1024:
                return f"[Archivo muy grande: {archivo.stat().st_size:,} bytes]"
            
            with open(archivo, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception as e:
            return f"[Error al leer: {str(e)}]"
    
    def explorar_directorio(directorio_actual, nivel=0):
        """Explora recursivamente un directorio"""
        resultado = []
        indentacion = "  " * nivel
        
        try:
            # Ordenar: directorios primero, luego archivos
            items = sorted(directorio_actual.iterdir(), 
                         key=lambda x: (x.is_file(), x.name.lower()))
            
            for item in items:
                if es_ignorado(item):
                    continue
                
                if item.is_dir():
                    resultado.append(f"{indentacion}📁 {item.name}/")
                    resultado.extend(explorar_directorio(item, nivel + 1))
                else:
                    tipo = obtener_tipo_archivo(item)
                    tamaño = item.stat().st_size
                    resultado.append(f"{indentacion}📄 {item.name} ({tamaño:,} bytes) [{tipo}]")
                    
                    if mostrar_contenido:
                        contenido = leer_contenido(item)
                        if contenido and not contenido.startswith("[Archivo muy grande"):
                            lineas = contenido.splitlines()
                            resultado.append(f"{indentacion}   └─ Contenido ({len(lineas)} líneas):")
                            resultado.append(f"{indentacion}   {'─' * 60}")
                            for linea in lineas:
                                resultado.append(f"{indentacion}   │ {linea}")
                            resultado.append(f"{indentacion}   {'─' * 60}")
                        elif contenido.startswith("[Archivo muy grande"):
                            resultado.append(f"{indentacion}   └─ {contenido}")
                        
        except PermissionError:
            resultado.append(f"{indentacion}❌ Permiso denegado")
        except Exception as e:
            resultado.append(f"{indentacion}❌ Error: {str(e)}")
        
        return resultado
    
    # Comenzar exploración
    directorio_path = Path(directorio).resolve()
    
    print("🔍 EXPLORANDO PROYECTO...")
    print(f"📁 Directorio raíz: {directorio_path}")
    print("=" * 80)
    
    # Explorar estructura
    estructura = explorar_directorio(directorio_path)
    
    # Mostrar resultados
    for linea in estructura:
        print(linea)
    
    # Guardar reporte si se solicita
    if guardar_reporte:
        archivo_reporte = f"reporte_proyecto_{directorio_path.name}.txt"
        with open(archivo_reporte, 'w', encoding='utf-8') as f:
            f.write(f"REPORTE DEL PROYECTO: {directorio_path.name}\n")
            f.write("=" * 80 + "\n")
            f.write(f"Directorio raíz: {directorio_path}\n")
            f.write("=" * 80 + "\n\n")
            for linea in estructura:
                f.write(linea + "\n")
        
        print(f"\n💾 Reporte guardado en: {archivo_reporte}")

def main():
    """Función principal con opciones"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Explora completamente la estructura de un proyecto'
    )
    parser.add_argument('directorio', nargs='?', default='.', 
                       help='Directorio a explorar (por defecto: directorio actual)')
    parser.add_argument('--sin-contenido', action='store_true',
                       help='Mostrar solo estructura, sin contenido de archivos')
    parser.add_argument('--guardar', action='store_true',
                       help='Guardar reporte completo en archivo')
    
    args = parser.parse_args()
    
    explorar_proyecto(
        directorio=args.directorio,
        mostrar_contenido=not args.sin_contenido,
        guardar_reporte=args.guardar
    )

if __name__ == "__main__":
    # Ejecutar directamente si no hay argumentos
    import sys
    if len(sys.argv) == 1:
        print("🚀 Explorando proyecto Analisis_convenio...")
        explorar_proyecto()
    else:
        main()