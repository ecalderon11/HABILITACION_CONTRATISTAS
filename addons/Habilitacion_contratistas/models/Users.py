from datetime import datetime
from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ResUsers(models.Model):
    _inherit = 'res.users'
    proceso = fields.Many2one('proceso', string='Proceso', editable=True)