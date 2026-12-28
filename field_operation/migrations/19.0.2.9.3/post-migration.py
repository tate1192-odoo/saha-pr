"""Fill the empty ``contact_id`` rows left by the old compute.

19.0.2.9.2 computed ``contact_id`` with ``address_get(["contact"])``, which
stopped at the customer company (a company's own ``type`` is ``contact``) and
the compute then dropped it for being a company: a company customer with
contact children stayed with an empty Contact.  A stored computed field is not
recomputed by ``-u``, so rows already in the database keep the empty value
until a ``partner_id``/``address_id`` write touches them.

Only the empty rows are recomputed here: ``contact_id`` is ``readonly=False``
and a contact chosen by hand must stay as it is.
"""

import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    if not version:
        return

    env = api.Environment(cr, SUPERUSER_ID, {})
    operations = env["field.operation"].with_context(active_test=False)
    empty = operations.search([("contact_id", "=", False)])
    if not empty:
        return

    fields = operations._fields
    env.add_to_compute(fields["contact_id"], empty)
    env.flush_all()
    # The stored phone mirror is computed from contact_id; a compute pass does
    # not mark its dependents, so it has to be recomputed on its own.
    env.add_to_compute(fields["contact_mobile"], empty)
    env.flush_all()
    operations.invalidate_recordset(["contact_id", "contact_mobile"])

    filled = operations.search_count(
        [("id", "in", empty.ids), ("contact_id", "!=", False)]
    )
    _logger.info(
        "field_operation: contact_id recomputed on %s rows, %s filled",
        len(empty),
        filled,
    )
