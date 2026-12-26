{
    "name": "Field Operation Mobile Demo",
    "version": "19.0.1.0.0",
    "category": "Services/Field Service",
    "summary": "Demo data so the mobile app can be tested on a fresh database",
    "description": """
Field Operation Mobile Demo
===========================

Seeds one fresh database with what the mobile clients need to be driven end to
end: two field workers, one office manager, six customers, two service types,
twelve jobs and the matching service forms. Every record carries the ``DEMO``
marker in its reference, and the users share one known password.

Install it only on demo / test databases. It depends on ``field_operation_api``
(job app) and ``field_operation_forms_api`` (forms app) so both clients find
their endpoints on the same database.
    """,
    "author": "Softteknik Bilişim",
    "website": "https://softteknik.com",
    "contributors": ["Softteknik Bilişim"],
    "images": ["static/description/icon.png"],
    "license": "AGPL-3",
    "sequence": 140,
    "depends": [
        "field_operation",
        "field_operation_forms",
        "field_operation_api",
        "field_operation_forms_api",
    ],
    "data": [],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "auto_install": False,
    "application": False,
}
