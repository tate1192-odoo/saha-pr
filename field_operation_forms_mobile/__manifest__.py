{
    "name": "Field Operation Forms Mobile",
    "version": "19.0.1.0.0",
    "category": "Services/Field Service",
    "summary": "Forms-only mobile API: the worker's form queue without the job list",
    "author": "Softteknik Bilişim",
    "website": "https://softteknik.com",
    "contributors": ["Softteknik Bilişim"],
    "images": ["static/description/icon.png"],
    "license": "AGPL-3",
    "sequence": 121,
    "depends": [
        "field_operation_mobile_api",
        "field_operation_forms",
    ],
    # Bu modul model/view/menu tanimlamiyor: kuyruk ucu mevcut kayitlar uzerinde
    # calisiyor, yetkiyi field_operation_forms'un ACL'i ve record rule'lari
    # veriyor. Yuklenecek veri dosyasi yok.
    "data": [],
    "installable": True,
    "auto_install": False,
    "application": False,
}
