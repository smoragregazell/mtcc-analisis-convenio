#!/usr/bin/env python3
"""
Script para explorar la estructura completa del proyecto Analisis_convenio
Muestra todas las carpetas, archivos y sus contenidos de manera organizada.
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple
import mimetypes

class ProjectExplorer:
    def __init__(self, root_path: str = "."):
        self.root_path = Path(root_path).resolve()
        self.ignored_dirs = {'.git', '__pycache__', '.venv', 'node_modules', '.pytest_cache'}
        self.ignored_files = {'.DS_Store', 'Thumbs.db'}
        self.max_file_size = 1024 * 1024  # 1MB límite para mostrar contenido completo
        
    def get_file_type(self, file_path: Path) -> str:
        """Determina el tipo de archivo basado en su extensión"""
        suffix = file_path.suffix.lower()
        if suffix in ['.py']:
            return 'Python'
        elif suffix in ['.md']:
            return 'Markdown'
        elif suffix in ['.yaml', '.yml']:
            return 'YAML'
        elif suffix in ['.csv']:
            return 'CSV'
        elif suffix in ['.txt']:
            return 'Text'
        elif suffix in ['.json']:
            return 'JSON'
        elif suffix in ['.xml']:
            return 'XML'
        elif suffix in ['.html', '.htm']:
            return 'HTML'
        elif suffix in ['.css']:
            return 'CSS'
        elif suffix in ['.js']:
            return 'JavaScript'
        elif suffix in ['.sql']:
            return 'SQL'
        else:
            return 'Other'
    
    def should_ignore(self, path: Path) -> bool:
        """Determina si un archivo o carpeta debe ser ignorado"""
        if path.name in self.ignored_dirs:
            return True
        if path.name in self.ignored_files:
            return True
        return False
    
    def get_file_content(self, file_path: Path) -> Tuple[str, str]:
        """Lee el contenido de un archivo si es posible y apropiado"""
        try:
            # Verificar tamaño del archivo
            file_size = file_path.stat().st_size
            if file_size > self.max_file_size:
                return f"[Archivo demasiado grande: {file_size:,} bytes]", "Large File"
            
            # Intentar leer como texto
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                return content, "Text"
                
        except Exception as e:
            return f"[Error al leer archivo: {str(e)}]", "Error"
    
    def explore_directory(self, directory: Path, level: int = 0) -> Dict:
        """Explora recursivamente un directorio y retorna su estructura"""
        result = {
            'type': 'directory',
            'name': directory.name,
            'path': str(directory.relative_to(self.root_path)),
            'children': []
        }
        
        try:
            items = sorted(directory.iterdir(), key=lambda x: (x.is_file(), x.name.lower()))
            
            for item in items:
                if self.should_ignore(item):
                    continue
                    
                if item.is_dir():
                    child_result = self.explore_directory(item, level + 1)
                    result['children'].append(child_result)
                else:
                    file_type = self.get_file_type(item)
                    content, content_type = self.get_file_content(item)
                    
                    file_info = {
                        'type': 'file',
                        'name': item.name,
                        'path': str(item.relative_to(self.root_path)),
                        'size': item.stat().st_size,
                        'file_type': file_type,
                        'content': content,
                        'content_type': content_type,
                        'line_count': len(content.splitlines()) if content_type == "Text" else 0
                    }
                    result['children'].append(file_info)
                    
        except PermissionError:
            result['error'] = "Permiso denegado"
        except Exception as e:
            result['error'] = str(e)
            
        return result
    
    def print_structure(self, structure: Dict, level: int = 0, max_level: int = None):
        """Imprime la estructura del proyecto de manera formateada"""
        indent = "  " * level
        
        if structure['type'] == 'directory':
            print(f"{indent}📁 {structure['name']}/")
            if max_level is None or level < max_level:
                for child in structure['children']:
                    self.print_structure(child, level + 1, max_level)
        else:
            file_info = structure
            size_str = f"({file_info['size']:,} bytes)"
            type_str = f"[{file_info['file_type']}]"
            lines_str = f"({file_info['line_count']} líneas)" if file_info['line_count'] > 0 else ""
            
            print(f"{indent}📄 {file_info['name']} {size_str} {type_str} {lines_str}")
    
    def print_content(self, structure: Dict, level: int = 0, show_content: bool = True):
        """Imprime el contenido de los archivos"""
        if structure['type'] == 'directory':
            for child in structure['children']:
                self.print_content(child, level + 1, show_content)
        else:
            file_info = structure
            print(f"\n{'='*80}")
            print(f"📄 ARCHIVO: {file_info['name']}")
            print(f"📁 RUTA: {file_info['path']}")
            print(f"📊 TAMAÑO: {file_info['size']:,} bytes")
            print(f"🏷️  TIPO: {file_info['file_type']}")
            print(f"📏 LÍNEAS: {file_info['line_count']}")
            print(f"{'='*80}")
            
            if show_content and file_info['content_type'] == "Text" and file_info['content']:
                print(file_info['content'])
            elif file_info['content_type'] == "Large File":
                print(file_info['content'])
            elif file_info['content_type'] == "Error":
                print(file_info['content'])
            else:
                print("[Archivo binario - contenido no mostrado]")
            
            print(f"{'='*80}\n")
    
    def generate_report(self, output_file: str = None):
        """Genera un reporte completo del proyecto"""
        print("🔍 Explorando proyecto...")
        structure = self.explore_directory(self.root_path)
        
        print(f"\n📋 ESTRUCTURA DEL PROYECTO: {self.root_path.name}")
        print("="*80)
        self.print_structure(structure)
        
        print(f"\n📄 CONTENIDO DE ARCHIVOS:")
        print("="*80)
        self.print_content(structure)
        
        # Guardar reporte en archivo si se especifica
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"REPORTE DEL PROYECTO: {self.root_path.name}\n")
                f.write("="*80 + "\n\n")
                f.write("ESTRUCTURA:\n")
                self._write_structure_to_file(f, structure)
                f.write("\n\nCONTENIDO DE ARCHIVOS:\n")
                self._write_content_to_file(f, structure)
            print(f"\n💾 Reporte guardado en: {output_file}")
    
    def _write_structure_to_file(self, file_handle, structure: Dict, level: int = 0):
        """Escribe la estructura en un archivo"""
        indent = "  " * level
        
        if structure['type'] == 'directory':
            file_handle.write(f"{indent}📁 {structure['name']}/\n")
            for child in structure['children']:
                self._write_structure_to_file(file_handle, child, level + 1)
        else:
            file_info = structure
            size_str = f"({file_info['size']:,} bytes)"
            type_str = f"[{file_info['file_type']}]"
            lines_str = f"({file_info['line_count']} líneas)" if file_info['line_count'] > 0 else ""
            file_handle.write(f"{indent}📄 {file_info['name']} {size_str} {type_str} {lines_str}\n")
    
    def _write_content_to_file(self, file_handle, structure: Dict):
        """Escribe el contenido de archivos en un archivo"""
        if structure['type'] == 'directory':
            for child in structure['children']:
                self._write_content_to_file(file_handle, child)
        else:
            file_info = structure
            file_handle.write(f"\n{'='*80}\n")
            file_handle.write(f"📄 ARCHIVO: {file_info['name']}\n")
            file_handle.write(f"📁 RUTA: {file_info['path']}\n")
            file_handle.write(f"📊 TAMAÑO: {file_info['size']:,} bytes\n")
            file_handle.write(f"🏷️  TIPO: {file_info['file_type']}\n")
            file_handle.write(f"📏 LÍNEAS: {file_info['line_count']}\n")
            file_handle.write(f"{'='*80}\n")
            
            if file_info['content_type'] == "Text" and file_info['content']:
                file_handle.write(file_info['content'])
            elif file_info['content_type'] == "Large File":
                file_handle.write(file_info['content'])
            elif file_info['content_type'] == "Error":
                file_handle.write(file_info['content'])
            else:
                file_handle.write("[Archivo binario - contenido no mostrado]")
            
            file_handle.write(f"\n{'='*80}\n\n")

def main():
    """Función principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Explora la estructura completa de un proyecto')
    parser.add_argument('path', nargs='?', default='.', 
                       help='Ruta del proyecto a explorar (por defecto: directorio actual)')
    parser.add_argument('--output', '-o', 
                       help='Archivo donde guardar el reporte completo')
    parser.add_argument('--structure-only', '-s', action='store_true',
                       help='Mostrar solo la estructura, sin contenido de archivos')
    parser.add_argument('--max-level', '-l', type=int,
                       help='Nivel máximo de profundidad para mostrar estructura')
    
    args = parser.parse_args()
    
    explorer = ProjectExplorer(args.path)
    
    if args.structure_only:
        print("🔍 Explorando estructura del proyecto...")
        structure = explorer.explore_directory(explorer.root_path)
        print(f"\n📋 ESTRUCTURA DEL PROYECTO: {explorer.root_path.name}")
        print("="*80)
        explorer.print_structure(structure, max_level=args.max_level)
    else:
        explorer.generate_report(args.output)

if __name__ == "__main__":
    main()