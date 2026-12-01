from odoo import _, api, fields, models


class FieldOperationFormsPest(models.Model):
    _name = "field.operation.forms.pest"
    _description = "Field Operation Forms Pest Line"
    _order = "sequence, id"

    name = fields.Char(string="Reference", default="/", index=True, copy=False)
    sequence = fields.Integer(default=10)
    forms_id = fields.Many2one(
        "field.operation.forms",
        string="Operation Form",
        required=True,
        ondelete="cascade",
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        related="forms_id.company_id",
        store=True,
        index=True,
    )
    customer_id = fields.Many2one(
        "res.partner",
        string="Customer",
        related="forms_id.customer_id",
        store=True,
    )
    user_id = fields.Many2one(
        "res.users",
        string="Created By",
        related="forms_id.user_id",
        store=True,
    )
    subject = fields.Char(related="forms_id.subject", store=True)
    status = fields.Selection(
        related="forms_id.status", string="Status", copy=False, store=True
    )
    start_date = fields.Datetime(related="forms_id.start_date", store=True)
    end_date = fields.Datetime(related="forms_id.end_date", store=True)
    product_id = fields.Many2one(
        "product.product",
        string="Product",
        domain="[('type', '=', 'consu')]",
    )
    product_uom = fields.Many2one(
        "uom.uom",
        string="Unit of Measure",
        compute="compute_product_uom",
        store=True,
        precompute=True,
    )
    product_qty = fields.Float(string="Quantity")
    used_equipment = fields.Char(string="Used Equipment")

    @api.depends("product_id")
    def compute_product_uom(self):
        for line in self:
            line.product_uom = line.product_id.uom_id if line.product_id else False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name") in (None, "", "/", "New", "Yeni", _("New")):
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code("field.forms.pest") or "/"
                )
        return super().create(vals_list)
