{
    "name": "Field Operation Flue",
    "version": "19.0.1.0.0",
    "category": "Services/Field Service",
    "summary": "Flue (chimney) cleaning reports and checklist",
    "description": """
Field Operation Flue
====================

Flue (chimney) cleaning record for field service operations, printed as the
Baca Temizlik Raporu (IBD-10001) report.

Features:
---------
* Flue identity: category, heating device, fuel, flue type and structure
* Measurement lines: hood, ducts, fan, control cover, filter, oven
* Ten item yes/no checklist, loaded automatically on flue operations
* Report number from its own sequence
* Report PDF printing the flue details, checklist, officer and signatures
    """,
    "author": "Softteknik Bilişim",
    "website": "https://softteknik.com",
    "contributors": ["Softteknik Bilişim"],
    "images": ["static/description/icon.png"],
    "license": "AGPL-3",
    "sequence": 126,
    "depends": [
        "field_operation",
    ],
    "data": [
        "security/ir.model.access.csv",
        "security/flue_security.xml",
        "data/ir_sequence_data.xml",
        "views/field_operation_view.xml",
        "report/flue_templates.xml",
        "report/flue_reports.xml",
    ],
    "demo": [],
    "assets": {},
    "external_dependencies": {},
    "installable": True,
    "auto_install": False,
    "application": False,
}
