from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime

class PruebaProvidencia(models.Model):
    _name = 'prueba.providencia'
    _description = 'Prueba providencia'
    candidato_id        = fields.Many2one('candidato', 'Candidato')
    candidato_estado    = fields.Char(string='Estado del candidato', compute='_compute_candidato_estado')
    _sql_constraints    = [
        ('candidato_id_uniq', 'unique (candidato_id)', 'El candidato ya esta ingresado.'),
    ]

    #---------- On create/modify -----------
    @api.model
    def create(self, values):
        candidato_id = values.get('candidato_id')
        if candidato_id:
            candidato = self.env['candidato'].browse(candidato_id)
            if candidato.estado != 'activo':
                raise ValidationError('No se puede solicitar la prueba providencia para el candidato con estado diferente de "Activo".')
            candidato.estado = 'providencia_solicitada'
            candidato.fecha_modif = datetime.now()
            candidato.contratista_fec = datetime.now()
            candidato.contratista_id = self.env.user
        return super(PruebaProvidencia, self).create(values)
    
    #---------- On unlink (delete) -----------
    def unlink(self):
        candidatos = self.mapped('candidato_id')
        res = super(PruebaProvidencia, self).unlink()
        candidatos.write({'estado': 'providencia_rechazada'})
        return res
    
    #---------- On change in search -----------
    @api.depends('candidato_id')
    def _compute_candidato_estado(self):
        for record in self:
            if record.candidato_id.estado != 'activo':
                record.candidato_estado = 'Ingrese el DPI o nombre del candidato a buscar.'
            else:
                record.candidato_estado = ''
    @api.onchange('candidato_id')
    def on_candidato_id_change(self):
        if self.candidato_id:
            if self.candidato_id.estado != 'activo':
                estado = dict(self.env['candidato'].fields_get(allfields=['estado'])['estado']['selection']).get(self.candidato_id.estado)
                self.candidato_estado = f"Este candidato no puede ser seleccionado dado que su estado es: {estado}."
            else:
                self.candidato_estado = 'Apto para su aprobación. (Se recomienda verificar sus datos antes de guardar los datos)'