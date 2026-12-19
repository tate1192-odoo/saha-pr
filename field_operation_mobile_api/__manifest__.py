{
    "name": "Field Operation Mobile API",
    "version": "19.0.1.4.1",
    "category": "Services/Field Service",
    "summary": "Mobile API for the field operation app",
    "author": "Softteknik Bilişim",
    "website": "https://softteknik.com",
    "license": "AGPL-3",
    "depends": [
        "field_operation",
        "field_operation_forms",
        "hr",
    ],
    "data": [
        "security/ir.model.access.csv",
        "data/mobile_request_cron.xml",
        "data/push_cron.xml",
    ],
    "pre_init_hook": "pre_init_hook",
    "installable": True,
    "application": False,
}
