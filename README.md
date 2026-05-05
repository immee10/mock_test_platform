# Mock Test Platform for Frappe / ERPNext

Custom Frappe app for institutes that sell subscription-based mock test series and let students attempt timer-based tests with detailed result analysis.

## Core Features

- Institute and student login flows
- Question bank managed by institutes
- Unit, chapter, topic, subject, full-length, and previous-year test series
- Timer-based online test attempts
- Auto-scoring for objective questions
- Result analysis by score, accuracy, time spent, subject, chapter, topic, and difficulty
- Student enrolment and subscription tracking
- Payment gateway integration points using ERPNext Payment Gateway Account / Payment Request

## Main Roles

- `Institute Admin`: manages institute profile, question bank, test series, pricing, enrolments
- `Question Manager`: uploads and reviews questions
- `Student`: buys subscriptions, attempts tests, views analysis
- `Education Admin`: platform owner / super admin

## Installation

Use this folder as a custom Frappe app inside a Bench environment.

```bash
cd frappe-bench
bench new-app mock_test_platform
```

Then replace the generated app folder with this app content, or copy the `mock_test_platform` package, `pyproject.toml`, and `MANIFEST.in` into the generated app.

```bash
bench --site your-site.local install-app mock_test_platform
bench --site your-site.local migrate
bench --site your-site.local clear-cache
```

## Payment Setup

1. Configure a Payment Gateway Account in ERPNext.
2. Create `Mock Subscription Plan` records for each institute package.
3. Use `mock_test_platform.api.payments.create_subscription_payment_request` to create checkout/payment requests.
4. Connect your gateway webhook to `mock_test_platform.api.payments.handle_payment_success` after verifying the gateway signature.

## Web Routes

- `/student-login`
- `/institute-login`
- `/mock-tests`
- `/test-attempt`
- `/test-result`

## API Entry Points

- `mock_test_platform.api.tests.start_test_attempt`
- `mock_test_platform.api.tests.save_answer`
- `mock_test_platform.api.tests.submit_test_attempt`
- `mock_test_platform.api.analysis.get_student_dashboard`
- `mock_test_platform.api.payments.create_subscription_payment_request`

## Suggested Next Build Steps

1. Run inside a real Frappe Bench and let Frappe import the DocTypes.
2. Add client-side Vue/Desk pages for rich question authoring and test-taking.
3. Wire a specific gateway such as Razorpay, Stripe, Paytm, or Cashfree.
4. Add bulk upload templates for Excel/CSV question import.
5. Add proctoring controls if required: tab-switch warnings, webcam snapshots, IP/device limits.
