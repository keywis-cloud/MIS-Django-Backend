# Demo Accounts

Run this once after Render deploy and migrations:

```bash
python manage.py seed_demo_workflow
```

Shared password for every account:

```text
MakerSpaceOps@123
```

| Tester | Email | What To Test |
| --- | --- | --- |
| Super Admin / Platform Admin | `platform.admin@makerspaceops.com` | Full platform-level login, admin access, organization visibility, highest-permission workflow checks. |
| Organization Admin | `org.admin@makerspaceops.com` | Organization dashboard, organization users, roles, invites, billing/subscriptions, lab creation/settings, approvals. |
| Lab Manager | `lab.manager@makerspaceops.com` | Lab dashboard, inventory CRUD, stock adjustment, machines, RFID, lab users, attendance and workflow operations. |
| Student / Project Owner | `student@makerspaceops.com` | Project ownership, project orders, cart, my orders, machine reservation, scan-machine start/stop flow. |
| Student (member demo) | `member@makerspaceops.com` | Same as Student: projects, cart/orders, machine bookings, attendance. |
| Join Requester | `join.request@makerspaceops.com` | Join Lab request flow and pending approval queue visibility from admin accounts. |

## Seeded Demo Data

The seed command creates:

- `MakerSpace Ops Demo Organisation`
- `Premium Workflow Lab`
- organization roles: Organisation Admin, Lab Manager, Student (display label)
- inventory category/unit/item and stock movement
- a pre-filled cart for `student@makerspaceops.com`
- `Demo Smart Prototype` project with student/member assignments
- a pending inventory order for approvals testing
- `Demo 3D Printer`
- an active approved reservation for scan-machine testing
- a pending machine reservation for approvals testing
- pending attendance regularization for approvals testing
- pending lab join request from `join.request@makerspaceops.com`
- billing subscription, invoice, and payment demo records

## Recommended Demo Walkthrough

1. Login as `org.admin@makerspaceops.com`.
2. Open My Organizations, then the demo organization.
3. Review Labs, Users, Billing, and Approvals.
4. Login as `lab.manager@makerspaceops.com`.
5. Review inventory, machines, lab users, RFID, and attendance.
6. Login as `student@makerspaceops.com`.
7. Test cart, checkout, My Orders, Projects, machine reservation, and Scan Machine.
8. Login as `join.request@makerspaceops.com`.
9. Open Join Lab and submit/review the requester workflow.
