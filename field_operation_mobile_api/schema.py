"""Whitelists and payload helpers shared by the mobile API controllers.

The API is schema-driven: the app renders whatever ``fields_get`` returns for
the whitelisted names, so a field the user's groups hide never leaves the
server and a field contributed by an installed service addon shows up without
a client change. A name whose addon is not installed does not exist on the
model at all, so ``fields_get`` drops it: the schema follows the installed
modules while this addon keeps depending only on the core modules (the
dependency direction stays ``field_operation_<service>`` -> ``field_operation``
and never back to ``field_operation_mobile_api``).
"""

#: Fields the mobile app may render on a job. A field missing here never
#: leaves the server; a field the user's groups hide never appears either
#: (``fields_get`` filters on the user's own groups). The two lists are
#: therefore the outer limit and the customer's group setup is the inner one.
JOB_FIELDS = [
    "name",
    "subject",
    "status",
    "start_date",
    "end_date",
    "partner_id",
    "person_ids",
    "team_id",
    "description",
    "solution",
    "signed",
    "service_price",
    "total_work",
]

#: Fields the service extensions add on ``field.operation``, by service type
#: code (the same codes the web view gates its block on).
JOB_TYPE_FIELDS = {
    "pest": [
        "pest_type_ids",
        "hygiene",
        "infestation",
        "insulation",
        "storage",
        "efk_ift",
        "monitors",
        "others",
        "residence",
        "place",
        "application_method",
        "application_place",
        "security_precautions",
        "responsible_manager_id",
    ],
    "grease_duct": [
        "grease_duct_no",
        "grease_access_status",
        "grease_access_note",
        "grease_next_cleaning_date",
        "grease_total_length",
    ],
}

#: Extension fields that are not tied to a service type: the machine tab of
#: ``field_operation_machine`` has no type gate in the web view either.
JOB_ALWAYS_FIELDS = [
    "machine_id",
    "machine_display_name",
    "machine_product",
    "machine_option",
    "machine_control_unit",
    "control_unit_serial",
    "machine_year",
    "machine_serial",
    "alarm_number",
    "machine_fault",
    "start_warranty_date",
    "end_warranty_date",
    "warranty_status",
    "machine_warranty",
    "machine_insurance",
    "spare_part_count",
    "spare_part_total",
]

#: One2many line model per service type on the operation side: the field on
#: ``field.operation``, the line model and the columns the app may show.
JOB_TYPE_LINES = {
    "pest": {
        "field": "pesticide_ids",
        "model": "field.operation.pesticide",
        "fields": ["product_id", "product_qty", "product_uom", "used_equipment"],
    },
    "grease_duct": {
        "field": "grease_duct_ids",
        "model": "field.operation.grease.duct",
        "fields": ["duct_type", "quantity", "length", "note"],
    },
}

#: Base job fields the worker may write through the generic save endpoint:
#: the outcome fields. Status has its own endpoint; the customer, the team and
#: the schedule belong to the office.
JOB_WRITABLE_FIELDS = {"description", "solution"}

FORM_FIELDS = [
    "name",
    "subject",
    "status",
    "start_date",
    "end_date",
    "customer_id",
    "operation_id",
    "person_ids",
    "description",
    "solution",
    "signed",
    "customer_signed_by",
    "signed_on",
    "staff_signed_by",
]

#: Extra form fields per service type, contributed by the extension modules.
TYPE_FIELDS = {
    "pest": [
        "hygiene",
        "infestation",
        "insulation",
        "storage",
        "efk_ift",
        "monitors",
        "others",
        "residence",
        "place",
        "application_method",
        "application_place",
        "security_precautions",
        "pest_type_ids",
        "responsible_manager_id",
    ],
    "disinfect": [
        "before_ph",
        "after_ph",
        "before_cl",
        "after_cl",
    ],
    "grease_duct": [
        "grease_duct_no",
        "grease_access_status",
        "grease_access_note",
        "grease_next_cleaning_date",
        "grease_total_length",
    ],
}

#: One2many line model per service type: the field on the form, the model and
#: the columns the app may show and write.
TYPE_LINES = {
    "pest": {
        "field": "pesticide_ids",
        "model": "field.operation.forms.pest",
        "fields": ["product_id", "product_qty", "used_equipment"],
    },
    "disinfect": {
        "field": "disinfect_ids",
        "model": "field.operation.forms.disinfect",
        "fields": [
            "product_id",
            "tank_dimensions",
            "cleaning",
            "disinfection",
            "ozone",
            "filter_change",
        ],
    },
    "grease_duct": {
        "field": "grease_duct_ids",
        "model": "field.operation.forms.grease_duct",
        "fields": ["duct_type", "quantity", "length", "note"],
    },
}

#: Never written through the generic save endpoints: the status has its own
#: transitions, the reference and the job link belong to the office.
SYSTEM_FIELDS = {"status", "name", "signed", "operation_id"}

#: Models the app may search by name (combo boxes in a form line). Anything
#: else stays unsearchable, so the endpoint cannot be used to enumerate users,
#: partners or other records.
LOOKUP_MODELS = {
    "product.product": "name",
    "field.disinfect.product": "name",
    "field.operation.pest.type": "name",
}

SIGNATURE_FIELDS = {
    "customer": ("customer_signature", "customer_signed_by"),
    "staff": ("staff_signature", "staff_signed_by"),
}


def field_schema(env, model, names):
    """Definitions of ``names`` the current user is allowed to read."""
    available = env[model].fields_get(names)
    schema = []
    for name in names:
        spec = available.get(name)
        if not spec:
            continue
        schema.append(
            {
                "name": name,
                "label": spec.get("string") or name,
                "type": spec.get("type"),
                "required": bool(spec.get("required")),
                "readonly": bool(spec.get("readonly")),
                "relation": spec.get("relation") or None,
                "selection": [
                    {"value": value, "label": label}
                    for value, label in (spec.get("selection") or [])
                ],
            }
        )
    return schema


def shape(record, schema):
    """Read ``schema`` off ``record`` and wrap relational values as id/name."""
    names = [spec["name"] for spec in schema]
    if not names:
        return {}
    raw = record.read(names)[0]
    values = {}
    for spec in schema:
        value = raw.get(spec["name"])
        if spec["type"] == "many2one" and isinstance(value, (list, tuple)):
            values[spec["name"]] = {"id": value[0], "name": value[1]} if value else None
        elif spec["type"] == "many2many" and isinstance(value, list):
            # ``read`` returns bare ids for m2m; resolving names needs a read
            # on the comodel, which a field worker may not have (hr.employee
            # is the usual case). Names only, through sudo.
            links = record[spec["name"]].sudo()
            values[spec["name"]] = [
                {"id": link.id, "name": link.display_name} for link in links
            ]
        else:
            values[spec["name"]] = value
    return values


def writable(schema):
    return [
        spec["name"]
        for spec in schema
        if not spec["readonly"] and spec["name"] not in SYSTEM_FIELDS
    ]


def schema_type(schema, name):
    for spec in schema:
        if spec["name"] == name:
            return spec["type"]
    return None


def service_type_of(form):
    return form.service_type_id.type or ""


def job_field_names(service_type):
    return JOB_FIELDS + JOB_ALWAYS_FIELDS + JOB_TYPE_FIELDS.get(service_type, [])


def job_schema(env, service_type):
    """The job schema for ``service_type``; missing addons drop their fields."""
    return field_schema(env, "field.operation", job_field_names(service_type))


def job_lines(env, service_type):
    """Line block definitions for ``service_type`` when its addon is installed."""
    spec = JOB_TYPE_LINES.get(service_type)
    if not spec or spec["model"] not in env:
        return []
    return [
        {
            "field": spec["field"],
            "fields": field_schema(env, spec["model"], spec["fields"]),
        }
    ]


def job_line_values(operation, service_type):
    """Line blocks with records for ``operation`` when the addon is installed."""
    env = operation.env
    spec = JOB_TYPE_LINES.get(service_type)
    if not spec or spec["model"] not in env:
        return []
    schema = field_schema(env, spec["model"], spec["fields"])
    return [
        {
            "field": spec["field"],
            "fields": schema,
            "records": [shape(line, schema) for line in operation[spec["field"]]],
        }
    ]


def job_writable(schema):
    """Fields the generic job save may write: outcomes plus extension fields."""
    return [
        name
        for name in writable(schema)
        if name in JOB_WRITABLE_FIELDS or name not in JOB_FIELDS
    ]


def _line_commands(operation, spec, block, env):
    """Update/create commands for a line block.

    Rows are updated in place (``id`` present) or created; a row the client
    dropped is left alone because the worker groups have no unlink right on
    the line models either — removing a line is an office action.
    """
    schema = field_schema(env, spec["model"], spec["fields"])
    allowed = set(writable(schema))
    existing = {line.id for line in operation[spec["field"]]}
    commands = []
    for item in block.get("records") or []:
        if not isinstance(item, dict):
            continue
        values = {}
        for name, value in item.items():
            if name not in allowed:
                continue
            values[name] = value["id"] if isinstance(value, dict) else value
        if not values:
            continue
        record_id = item.get("id")
        if isinstance(record_id, int) and record_id in existing:
            commands.append((1, record_id, values))
        elif not record_id:
            commands.append((0, 0, values))
    return commands


def job_save_values(operation, body):
    """Translate the client payload into an ORM write dict for a job."""
    env = operation.env
    service_type = operation.service_type_id.type or ""
    schema = job_schema(env, service_type)
    allowed = set(job_writable(schema))
    values = {}
    for name, value in (body.get("values") or {}).items():
        if name not in allowed:
            continue
        if isinstance(value, dict) and "id" in value:
            values[name] = value["id"]
        elif isinstance(value, list) and schema_type(schema, name) == "many2many":
            ids = [item["id"] if isinstance(item, dict) else item for item in value]
            values[name] = [(6, 0, ids)]
        else:
            values[name] = value

    spec = JOB_TYPE_LINES.get(service_type)
    if spec and spec["model"] in env and isinstance(body.get("lines"), list):
        blocks = {
            block.get("field"): block
            for block in body["lines"]
            if isinstance(block, dict)
        }
        block = blocks.get(spec["field"])
        if block is not None:
            commands = _line_commands(operation, spec, block, env)
            if commands:
                values[spec["field"]] = commands
    return values
