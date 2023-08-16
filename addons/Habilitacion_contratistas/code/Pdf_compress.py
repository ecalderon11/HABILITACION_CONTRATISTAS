from dotenv import load_dotenv
import logging
import os
#-----------------------------------------------------------------
#-----------------------------------------------------------------
env_path = '/mnt/extra-addons/Habilitacion_contratistas/.env'
load_dotenv(dotenv_path=env_path)
_logger = logging.getLogger(__name__)
#-----------------------------------------------------------------
#-----------------------------------------------------------------
#-----------------------------------------------------------------
def compress_pdf(input_file_path):
    """
        Método para comprimir el archivo .pdf utilizando la API de 
        ILovePDF (Actualmente se usa la versión gratuita con 250
        compresiones al mes maximas)
    """
    try:
        return 'a'
        os.system('pdf-compressor --set-api-key ' + os.getenv('PDF_PUBLICKEY'))
        os.system("pdf-compressor '" + input_file_path + "'")
        _logger.debug("¡PDF comprimido exitosamente!")
        rename_and_delete_files(input_file_path)
    except Exception as e:
        _logger.error(f"!!!!!!!!Error: {e}")
#-----------------------------------------------------------------
#-----------------------------------------------------------------
def rename_and_delete_files(pdf_path):
    """
        Método para reemplazar el archivo original por el archivo 
        .pdf comprimido
    """
    _logger.debug("Reemplazando pdf antiguo por comprimido")
    file_name = os.path.basename(pdf_path)
    compressed_pdf_path = os.path.join(os.path.dirname(pdf_path), file_name.replace(".pdf", "-compressed.pdf"))
    if os.path.exists(compressed_pdf_path):
        os.remove(pdf_path)
        _logger.debug(f"Se ha eliminado el archivo '{file_name}'.")
        os.rename(compressed_pdf_path, pdf_path)
        _logger.debug(f"Se ha renombrado '{compressed_pdf_path}' a '{file_name}'.")
    else:
        _logger.error("El archivo comprimido no existe.")
#-----------------------------------------------------------------
#-----------------------------------------------------------------