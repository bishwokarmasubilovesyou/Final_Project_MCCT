
from auth_service import register_customer, login_user

# Test customer registration
success, message = register_customer(
    "Test Customer",
    "testcustomer@example.com",
    "9800000001",
    "TestPassword123"
)

print("Registration:", message)

# Test customer login
if success:
    login_success, login_message, user = login_user(
        "testcustomer@example.com",
        "TestPassword123"
    )

    print("Login:", login_message)

    if login_success:
        print("User name:", user["full_name"])
        print("User role:", user["role"])
