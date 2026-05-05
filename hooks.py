app_name = "mock_test_platform"
app_title = "Mock Test Platform"
app_publisher = "Codex"
app_description = "Custom mock test, result analysis, and subscription platform for Frappe / ERPNext"
app_email = "admin@example.com"
app_license = "MIT"

app_include_css = "/assets/mock_test_platform/css/mock_test_platform.css"

fixtures = [
    {
        "dt": "Role",
        "filters": [
            ["role_name", "in", ["Institute Admin", "Question Manager", "Student", "Education Admin"]]
        ],
    }
]

website_route_rules = [
    {"from_route": "/student-login", "to_route": "student-login"},
    {"from_route": "/institute-login", "to_route": "institute-login"},
    {"from_route": "/mock-tests", "to_route": "mock-tests"},
    {"from_route": "/test-attempt/<path:name>", "to_route": "test-attempt"},
    {"from_route": "/test-result/<path:name>", "to_route": "test-result"},
]

doc_events = {
    "Mock Test Attempt": {
        "before_save": "mock_test_platform.api.analysis.update_attempt_metrics",
    }
}
