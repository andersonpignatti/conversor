import subprocess
import os
from pathlib import Path
import argparse
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading

def pdf_to_azw3_calibre(pdf_path, output_dir=None):
    """
    Converte PDF para AZW3 usando Calibre
    """
    if output_dir is None:
        output_dir = os.path.dirname(pdf_path)
    
    pdf_path = Path(pdf_path)
    output_path = Path(output_dir) / f"{pdf_path.stem}.azw3"
    
    try:
        # Comando do Calibre para conversão
        cmd = [
            'ebook-convert',
            str(pdf_path),
            str(output_path),
            '--output-profile', 'kindle',
            '--enable-heuristics'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        if result.returncode == 0:
            print(f"Conversão concluída: {output_path}")
            return str(output_path)
        else:
            print(f"Erro na conversão: {result.stderr}")
            return None
            
    except subprocess.CalledProcessError as e:
        print(f"Erro ao executar Calibre: {e}")
        return None
    except FileNotFoundError:
        print("Calibre não encontrado. Instale o Calibre primeiro.")
        return None

class PDFtoAZW3Converter:
    def __init__(self, root):
        self.root = root
        self.root.title("Conversor PDF para AZW3")
        self.root.geometry("500x200")
        
        self.setup_ui()
        
    def setup_ui(self):
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Seleção de arquivo
        ttk.Label(main_frame, text="Arquivo PDF:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.file_path = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.file_path, width=50).grid(row=1, column=0, padx=5)
        ttk.Button(main_frame, text="Procurar", command=self.browse_file).grid(row=1, column=1, padx=5)
        
        # Botão de conversão
        self.convert_btn = ttk.Button(main_frame, text="Converter para AZW3", command=self.start_conversion)
        self.convert_btn.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Barra de progresso
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # Status
        self.status_label = ttk.Label(main_frame, text="Pronto")
        self.status_label.grid(row=4, column=0, columnspan=2)
        
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Selecione o arquivo PDF",
            filetypes=[("PDF Files", "*.pdf"), ("All Files", "*.*")]
        )
        if filename:
            self.file_path.set(filename)
            
    def start_conversion(self):
        if not self.file_path.get():
            messagebox.showerror("Erro", "Selecione um arquivo PDF primeiro!")
            return
            
        self.convert_btn.config(state='disabled')
        self.progress.start()
        self.status_label.config(text="Convertendo...")
        
        thread = threading.Thread(target=self.convert_file)
        thread.daemon = True
        thread.start()
        
    def convert_file(self):
        try:
            pdf_path = self.file_path.get()
            resultado = pdf_to_azw3_calibre(pdf_path)
            self.root.after(0, self.conversion_complete, resultado)
        except Exception as e:
            self.root.after(0, self.conversion_error, str(e))
            
    def conversion_complete(self, resultado):
        self.progress.stop()
        self.convert_btn.config(state='normal')
        
        if resultado:
            self.status_label.config(text="Conversão concluída!")
            messagebox.showinfo("Sucesso", f"Arquivo convertido:\n{resultado}")
        else:
            self.status_label.config(text="Falha na conversão")
            
    def conversion_error(self, error_msg):
        self.progress.stop()
        self.convert_btn.config(state='normal')
        self.status_label.config(text="Erro na conversão")
        messagebox.showerror("Erro", f"Ocorreu um erro:\n{error_msg}")

def batch_convert_pdf_to_azw3(input_path, output_dir=None, recursive=False):
    """
    Converte múltiplos arquivos PDF para AZW3
    """
    input_path = Path(input_path)
    pdf_files = []
    
    if input_path.is_file() and input_path.suffix.lower() == '.pdf':
        pdf_files = [input_path]
    elif input_path.is_dir():
        if recursive:
            pdf_files = list(input_path.rglob('*.pdf'))
        else:
            pdf_files = list(input_path.glob('*.pdf'))
    
    if not pdf_files:
        print("Nenhum arquivo PDF encontrado!")
        return []
    
    converted_files = []
    for pdf_file in pdf_files:
        print(f"Convertendo: {pdf_file.name}")
        result = pdf_to_azw3_calibre(pdf_file, output_dir)
        if result:
            converted_files.append(result)
    
    return converted_files

def main_cli():
    parser = argparse.ArgumentParser(description='Conversor PDF para AZW3')
    parser.add_argument('input', help='Arquivo PDF ou diretório com arquivos PDF')
    parser.add_argument('-o', '--output', help='Diretório de saída')
    parser.add_argument('-r', '--recursive', action='store_true', 
                       help='Buscar arquivos PDF recursivamente')
    
    args = parser.parse_args()
    
    converted = batch_convert_pdf_to_azw3(args.input, args.output, args.recursive)
    
    if converted:
        print(f"\nConversão concluída! {len(converted)} arquivos convertidos:")
        for file in converted:
            print(f"  - {file}")
    else:
        print("Nenhum arquivo foi convertido.")
        sys.exit(1)

if __name__ == "__main__":
    # Se não houver argumentos de linha de comando, abre a interface gráfica
    if len(sys.argv) == 1:
        root = tk.Tk()
        app = PDFtoAZW3Converter(root)
        root.mainloop()
    else:
        # Se houver argumentos, usa a linha de comando
        main_cli()