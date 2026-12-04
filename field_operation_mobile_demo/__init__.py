"""Seed data for the mobile app demo database.

Installed on a fresh database so the app can be opened and driven end to end
without a customer's real data or password: two field workers, one office
manager, six customers, three service types, twelve jobs and the matching forms.

Every record is findable by its ``demo`` marker in the reference, and the users
share one password so the sign-in screen can be filled in seconds.
"""

from datetime import timedelta

from odoo import fields

PASSWORD = "demo1234"
MARKER = "DEMO"

CUSTOMERS = [
    ("Marmara Gıda Sanayi A.Ş.", "İstanbul", "Tuzla", "0216 000 00 01"),
    ("Ege Tekstil Ltd. Şti.", "İzmir", "Bornova", "0232 000 00 02"),
    ("Anadolu Otel İşletmeleri", "Ankara", "Çankaya", "0312 000 00 03"),
    ("Beyaz Fırın Zinciri", "İstanbul", "Kadıköy", "0216 000 00 04"),
    ("Akdeniz Market", "Antalya", "Muratpaşa", "0242 000 00 05"),
    ("Karadeniz Lojistik", "Trabzon", "Ortahisar", "0462 000 00 06"),
]

# Base selection only: pest/disinfect codes come from the extension addons,
# which a demo database may not have installed.
SERVICE_TYPES = [("general", "İlaçlama"), ("other", "Dezenfeksiyon")]

SUBJECTS = [
    "Haşere ve kemirgen kontrolü",
    "Periyodik ilaçlama",
    "Davlumbaz ve kanal dezenfeksiyonu",
    "Depo ilaçlama",
    "Su deposu temizliği",
    "Kemirgen istasyon kontrolü",
]


def post_init_hook(env):
    company = env.company
    Users = env["res.users"].with_context(no_reset_password=True)
    base_group = env.ref("base.group_user")
    worker_group = env.ref("field_operation.service_group_worker")
    office_group = env.ref("field_operation.service_group_user")
    manager_group = env.ref("field_operation.service_group_manager")
    forms_group = env.ref("field_operation_forms.forms_user")

    def make_user(login, name, groups):
        user = Users.create(
            {
                "name": name,
                "login": login,
                "email": login,
                "password": PASSWORD,
                "company_id": company.id,
                "group_ids": [(6, 0, [base_group.id, forms_group.id] + groups)],
            }
        )
        employee = env["hr.employee"].create(
            {"name": name, "user_id": user.id, "company_id": company.id}
        )
        return user, employee

    worker, worker_emp = make_user(
        "saha@demo.local", "Mehmet Yılmaz", [worker_group.id]
    )
    worker2, worker2_emp = make_user(
        "saha2@demo.local", "Ayşe Demir", [worker_group.id]
    )
    office, office_emp = make_user(
        "ofis@demo.local", "Zeynep Kaya", [office_group.id, manager_group.id]
    )

    team = env["field.operation.team"].create(
        {
            "name": f"{MARKER} Saha Ekibi",
            "team_leader_id": office.id,
            "team_head_id": office_emp.id,
            "team_members_ids": [(6, 0, [worker_emp.id, worker2_emp.id])],
        }
    )

    partners = [
        env["res.partner"].create(
            {
                "name": name,
                "city": city,
                "street": district,
                "phone": phone,
                "company_type": "company",
            }
        )
        for name, city, district, phone in CUSTOMERS
    ]

    types = {
        code: env["field.operation.type"].create(
            {"name": f"{MARKER} {label}", "type": code}
        )
        for code, label in SERVICE_TYPES
    }

    now = fields.Datetime.now()
    jobs = [
        # (offset days, status, customer index, employee, type code)
        (-9, "done", 0, worker_emp, "general"),
        (-7, "done", 1, worker2_emp, "other"),
        (-5, "done", 2, worker_emp, "general"),
        (-3, "done", 3, worker2_emp, "general"),
        (-1, "progress", 4, worker_emp, "other"),
        (0, "planned", 0, worker_emp, "general"),
        (0, "planned", 5, worker_emp, "other"),
        (0, "planned", 1, worker2_emp, "general"),
        (1, "planned", 2, worker_emp, "general"),
        (1, "planned", 3, worker2_emp, "other"),
        (2, "planned", 4, worker_emp, "general"),
        (3, "planned", 5, worker2_emp, "general"),
    ]

    Operation = env["field.operation"]
    Form = env["field.operation.forms"]
    for index, (offset, status, partner_index, employee, type_code) in enumerate(jobs):
        partner = partners[partner_index]
        start = now + timedelta(days=offset, hours=9)
        operation = Operation.create(
            {
                "subject": f"{SUBJECTS[index % len(SUBJECTS)]} - {partner.name[:18]}",
                "partner_id": partner.id,
                "person_ids": [(6, 0, [employee.id])],
                "team_id": team.id,
                "service_type_id": types[type_code].id,
                "status": status,
                "start_date": start,
                "end_date": (
                    start + timedelta(hours=2) if status != "planned" else False
                ),
                "user_id": office.id if status != "planned" else False,
                "description": (
                    "<p>Müşteri talebi: rutin kontrol ve uygulama. "
                    "Girişte güvenlik görevlisine bilgi verilecek.</p>"
                ),
            }
        )
        Form.create(
            {
                "subject": f"{MARKER} Servis Formu {index + 1:02d}",
                "operation_id": operation.id,
                "customer_id": partner.id,
                "person_ids": [(6, 0, [employee.id])],
                "team_id": team.id,
                "service_type_id": types[type_code].id,
                "status": "completed" if status == "done" else "new",
                "user_id": False,
                "start_date": start,
                "description": (
                    "<p>Uygulama yapılacak alanlar: mutfak, depo, çöp alanı.</p>"
                ),
                "solution": (
                    "<p>Uygulama tamamlandı, ilaçlama kaydı müşteriye bırakıldı.</p>"
                    if status == "done"
                    else False
                ),
            }
        )
