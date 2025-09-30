import os
import sys
import time
import subprocess
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- CONFIGURAÇÃO ---
# Altere os caminhos abaixo de acordo com a sua necessidade.
PASTA_PARA_MONITORAR = r"E:\converter\arquivos_doc"
PASTA_DE_SAIDA = r"E:\converter\arquivos_pdf"
CAMINHO_SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
# Adicionado as extensões do Excel à lista de monitoramento
EXTENSOES_MONITORADAS = ('.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx')
# --- FIM DA CONFIGURAÇÃO ---


def converter_para_pdf(caminho_arquivo):
    """
    Converte um arquivo de Word ou Excel para PDF usando o LibreOffice.
    """
    # Garante que a pasta de saída exista
    os.makedirs(PASTA_DE_SAIDA, exist_ok=True)
    
    print(f"Iniciando conversão de: {caminho_arquivo}")
    
    # O LibreOffice é inteligente o suficiente para aplicar o filtro de 
    # conversão correto (writer_pdf_Export ou calc_pdf_Export) 
    # com base na extensão do arquivo de entrada.
    comando = [
        CAMINHO_SOFFICE,  # Usando o caminho completo, é mais robusto!
        '--headless',
        '--convert-to', 'pdf', # 'pdf' sozinho geralmente funciona para ambos
        '--outdir', PASTA_DE_SAIDA,
        caminho_arquivo
    ]
    
    try:
        # Executa o comando no terminal
        # Configurando o PATH para garantir que o SO encontre o soffice.exe
        env = os.environ.copy()
        # Adiciona o diretório do soffice.exe ao PATH temporariamente
        env['PATH'] = os.path.dirname(CAMINHO_SOFFICE) + os.pathsep + env['PATH']
        
        subprocess.run(comando, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        
        print(f"✅ Sucesso! Arquivo convertido e salvo em: {PASTA_DE_SAIDA}")
        
        # Se desejar apagar o arquivo original após a conversão, descomente a linha abaixo:
        os.remove(caminho_arquivo)
        print(f"Arquivo original '{caminho_arquivo}' removido.")
        return True
    except FileNotFoundError:
        print("\n❌ ERRO CRÍTICO: O comando 'soffice' não foi encontrado.")
        print(f"Verifique se o LibreOffice está instalado no caminho: {CAMINHO_SOFFICE}")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro durante a conversão de {caminho_arquivo}.")
        print(f"Erro retornado pelo LibreOffice: {e.stderr.decode('utf-8', 'ignore')}")
        return False
    except Exception as e:
        print(f"❌ Ocorreu um erro inesperado: {e}")
        return False


class MonitorHandler(FileSystemEventHandler):
    """
    Handler que reage a eventos do sistema de arquivos.
    """
    def on_created(self, event):
        """
        Chamado quando um arquivo ou pasta é criado.
        """
        # Verifica se o arquivo é um dos tipos suportados
        if not event.is_directory and event.src_path.lower().endswith(EXTENSOES_MONITORADAS):
            print(f"\nNovo arquivo detectado: {os.path.basename(event.src_path)}")
            # Pequena pausa para garantir que o arquivo foi completamente salvo no disco
            time.sleep(2) 
            converter_para_pdf(event.src_path)


if __name__ == "__main__":
    # Garante que a pasta de monitoramento exista
    os.makedirs(PASTA_PARA_MONITORAR, exist_ok=True)
    
    print("--- INICIANDO AUTOMAÇÃO DE CONVERSÃO ---")
    
    # 1. Conversão dos arquivos já existentes na pasta
    print(f"Verificando arquivos existentes em: {PASTA_PARA_MONITORAR}")
    arquivos_encontrados = 0
    for nome_arquivo in os.listdir(PASTA_PARA_MONITORAR):
        caminho_completo = os.path.join(PASTA_PARA_MONITORAR, nome_arquivo)
        # Usa a lista EXTENSOES_MONITORADAS
        if os.path.isfile(caminho_completo) and nome_arquivo.lower().endswith(EXTENSOES_MONITORADAS):
            arquivos_encontrados += 1
            converter_para_pdf(caminho_completo)
            
    if arquivos_encontrados == 0:
        print("Nenhum arquivo de Word ou Excel encontrado para converter inicialmente.")

    # 2. Configuração e início do monitoramento em tempo real
    print("\n---------------------------------------------------")
    print(f"✅ Monitoramento em tempo real iniciado.")
    print(f"Observando a pasta: {PASTA_PARA_MONITORAR}")
    print(f"Qualquer novo arquivo (.doc, .docx, .xls, .xlsx) será convertido automaticamente.")
    print("(Pressione Ctrl+C para encerrar)")
    

    event_handler = MonitorHandler()
    observer = Observer()
    observer.schedule(event_handler, PASTA_PARA_MONITORAR, recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nEncerrando o monitoramento...")
        observer.stop()
    observer.join()
    print("Programa finalizado.")