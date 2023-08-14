from ..code.OKMDocuments import OkmDocument
from ..code.Pdf_compress import compress_pdf
from dotenv import load_dotenv
from odoo import models, fields, api
from odoo.exceptions import ValidationError
import base64
import os
#-----------------------------------------------------------------
#-----------------------------------------------------------------
env_path = '/mnt/extra-addons/Habilitacion_contratistas/.env'
load_dotenv(dotenv_path=env_path)
tmp_folder = os.getenv('TMP_FOLDER')
tmp_folder_d = os.getenv('TMP_FOLDER_DOWNLOAD')
document_api = OkmDocument(os.getenv('OPENKM_USER'), os.getenv('OPENKM_PASSWORD'), os.getenv('OPENKM_URL'))
#-----------------------------------------------------------------
#-----------------------------------------------------------------
class Ruta(models.Model):
    """
        Modelo utilizado para almacenar las rutas de los documentos subidos
        en OPENKM
    """
    _name           = 'documento.ruta'
    _description    = 'Ruta del documento'
    documento       = fields.Many2one('documento', 'Documento')
    cat_archivo     = fields.Char(string='Categoria del archivo', help='Categoria de archivo a subir.')
    nombre_archivo  = fields.Char(string='Nombre del archivo', help='Nombre del archivo.')
    openkm_uid      = fields.Char(string='OpenKM UID')
    ruta            = fields.Char(string='Ruta')
    archivo         = fields.Binary(string='Archivo', required=True)
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    @api.model
    def create(self, vals):
        """
            Método sobreescrito de odoo (@override) el cual es llamado siempre
            que se cree un nuevo registro para el modelo Ruta
        """
        # Verifica que exista un nombre para el archivo
        if not vals['nombre_archivo']:
            raise ValidationError("Ingrese un nombre para identificar al archivo.")
        # Crea el registro y cambia el nombre para que este tenga el formato requerido con
        # su terminación .pdf
        nueva_Ruta = super(Ruta, self).create(vals)
        nueva_Ruta.nombre_archivo = nueva_Ruta.documento.estado.estado + ' - '+ vals['nombre_archivo'] + '.pdf'
        file_path = os.path.join(tmp_folder, nueva_Ruta.nombre_archivo)
        # Guarda el documento subido en la carpeta temporal
        with open(file_path, 'wb') as file:
            file.write(base64.b64decode(vals["archivo"]))
        # Envia a comprimir el documento .pdf
        compress_pdf(file_path)
        # Vacia el binario
        nueva_Ruta.archivo = False
        return nueva_Ruta
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    def Descargar_archivo(self):
        """
            Método el cual llama la función que descarga desde OpenKM el documento
            y lo almacena en la carpeta temporal para poder luego descargarlo desde
            el return de odoo
        """
        if self.cat_archivo != 'CV' and self.cat_archivo != 'DPI':
            document_api.getDocument(self.openkm_uid, self.nombre_archivo)
        return {             
            'type'              : 'ir.actions.act_url',                         
            'target'            : 'new',             
            'url'               : tmp_folder_d + self.nombre_archivo,
            'download_filename' : self.nombre_archivo,          
        }
    #-----------------------------------------------------------------
    #-----------------------------------------------------------------
    
       