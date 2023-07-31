import os
import logging
_logger = logging.getLogger(__name__)

def compress_pdf(input_file_path):
    try:
        _logger.debug("******** A COMPRIMIR:" + input_file_path)
        os.system('pdf-compressor --set-api-key project_public_c2d99758c516b481b436b67aebea36a4_VyO0Gd3012b2c84ef84a547d2021f912d35f9')
        os.system("pdf-compressor '" + input_file_path + "'")
        _logger.debug("¡PDF comprimido exitosamente!")
        _logger.debug("Renombrando pdf antiguo")
        rename_and_delete_files(input_file_path)
    except Exception as e:
        _logger.error(f"!!!!!!!!Error: {e}")
def rename_and_delete_files(pdf_path):
    file_name = os.path.basename(pdf_path)
    compressed_pdf_path = os.path.join(os.path.dirname(pdf_path), file_name.replace(".pdf", "-compressed.pdf"))
    if os.path.exists(compressed_pdf_path):
        os.remove(pdf_path)
        _logger.debug(f"Se ha eliminado el archivo '{file_name}'.")
        os.rename(compressed_pdf_path, pdf_path)
        _logger.debug(f"Se ha renombrado '{compressed_pdf_path}' a '{file_name}'.")
    else:
        _logger.error("El archivo comprimido no existe.")