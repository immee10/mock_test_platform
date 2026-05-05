from frappe import _


def get_data():
    return [
        {
            "module_name": "Mock Test Platform",
            "category": "Modules",
            "label": _("Mock Test Platform"),
            "color": "#1F7A8C",
            "icon": "octicon octicon-checklist",
            "type": "module",
            "description": _("Online mock tests, subscriptions, and result analysis"),
        }
    ]
