# field_operation_mobile_api/models/field_operation.py

from odoo import api, models

TITLE_ASSIGNED = "Yeni iş atandı"
TITLE_CANCELLED = "İş iptal edildi"


class FieldOperation(models.Model):
    """Mobile push on the two events a field worker cares about.

    Assignment: whoever is *newly* on the job (person, team leader, team
    head) gets one notification; re-saving the record or editing unrelated
    fields must not buzz the phone again. Cancellation: everyone on the job
    is told once, when the status becomes ``cancel``.
    """

    _inherit = "field.operation"

    def _mobile_people(self):
        """Users on this job that should hear about it.

        The user who made the change is skipped: the office worker filling
        the form does not need a push for the tap he just made.
        """
        users = self.env["res.users"]
        for employee in self.person_ids | self.team_head:
            if employee.user_id:
                users |= employee.user_id
        if self.team_leader_id:
            users |= self.team_leader_id
        return users - self.env.user

    def _mobile_push_job(self, users, title, event):
        """Queue the push for ``users`` about this job (one row per user)."""
        Message = self.env["field.operation.push.message"]
        for job in self:
            body = " · ".join(
                part
                for part in (
                    job.name,
                    job.subject,
                    job.partner_id.display_name if job.partner_id else False,
                )
                if part
            )
            payload = {"type": "job", "job_id": str(job.id), "event": event}
            Message._enqueue(users, title, body, payload)

    @api.model_create_multi
    def create(self, vals_list):
        operations = super().create(vals_list)
        for operation in operations:
            if operation.status != "cancel":
                operation._mobile_push_job(
                    operation._mobile_people(), TITLE_ASSIGNED, "assigned"
                )
        return operations

    def write(self, vals):
        watched = {"person_ids", "team_head", "team_leader_id", "status"}
        if not (watched & set(vals)):
            return super().write(vals)
        before = {operation.id: operation._mobile_people() for operation in self}
        before_status = {operation.id: operation.status for operation in self}
        result = super().write(vals)
        for operation in self:
            if operation.status == "cancel" and before_status[operation.id] != "cancel":
                # Closed jobs are not re-announced as an assignment.
                operation._mobile_push_job(
                    operation._mobile_people(), TITLE_CANCELLED, "cancelled"
                )
                continue
            new_users = operation._mobile_people() - before[operation.id]
            if new_users:
                operation._mobile_push_job(new_users, TITLE_ASSIGNED, "assigned")
        return result
