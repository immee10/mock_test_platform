import frappe
from frappe import _
from frappe.utils import add_months, nowdate


@frappe.whitelist()
def create_subscription_payment_request(subscription_plan):
    plan = frappe.get_doc("Mock Subscription Plan", subscription_plan)
    if not plan.enabled:
        frappe.throw(_("This subscription plan is not available."))

    student = frappe.session.user
    order = frappe.new_doc("Mock Payment Order")
    order.student = student
    order.subscription_plan = plan.name
    order.amount = plan.price
    order.currency = plan.currency
    order.status = "Pending"
    order.insert(ignore_permissions=False)

    payment_request = frappe.get_doc(
        {
            "doctype": "Payment Request",
            "payment_request_type": "Inward",
            "party_type": "Customer",
            "party": _get_or_create_customer(student),
            "currency": plan.currency,
            "grand_total": plan.price,
            "subject": f"Subscription: {plan.plan_name}",
            "reference_doctype": "Mock Payment Order",
            "reference_name": order.name,
        }
    )
    payment_request.insert(ignore_permissions=False)
    payment_request.submit()

    order.payment_request = payment_request.name
    order.save(ignore_permissions=False)

    return {"order": order.name, "payment_request": payment_request.name, "payment_url": payment_request.payment_url}


def _get_or_create_customer(user):
    customer = frappe.db.get_value("Customer", {"email_id": user}, "name")
    if customer:
        return customer

    doc = frappe.get_doc({"doctype": "Customer", "customer_name": user, "customer_type": "Individual", "email_id": user})
    doc.insert(ignore_permissions=True)
    return doc.name


@frappe.whitelist()
def handle_payment_success(payment_order, gateway_reference=None):
    order = frappe.get_doc("Mock Payment Order", payment_order)
    plan = frappe.get_doc("Mock Subscription Plan", order.subscription_plan)

    order.status = "Paid"
    order.gateway_reference = gateway_reference
    order.save(ignore_permissions=True)

    enrolment = frappe.new_doc("Mock Student Subscription")
    enrolment.student = order.student
    enrolment.subscription_plan = plan.name
    enrolment.starts_on = nowdate()
    enrolment.ends_on = add_months(nowdate(), plan.duration_months)
    enrolment.payment_order = order.name
    enrolment.status = "Active"
    enrolment.insert(ignore_permissions=True)

    return {"subscription": enrolment.name, "status": "Active"}
